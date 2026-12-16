"""
Workday file-integrity beacon (inotify), shipped from the workday-git-repo.

The stock salt.beacons.inotify needs pyinotify, which cannot run on the Salt onedir Python (3.12+ has no asyncore).
This beacon talks to the kernel inotify API through ctypes, so it needs nothing installed on the minion. It keeps the
stock beacon's configuration shape and event fields, so the pillar and the reactor read the same as for the stock one.

Pillar (see pillar/workday_beacons.sls); `beacon_module` keeps the event tag as `inotify`::

    beacons:
      inotify:
        - beacon_module: workday_inotify
        - files:
            /tmp/workday/app.conf:
              mask: [modify, create, delete, attrib]
        - interval: 5

Event tag: salt/beacon/<minion id>/inotify/<path>
Event data: {"tag": path, "path": path, "change": "modify|create|delete|attrib", "<change>": True}

A file is watched through its parent directory and matched by name, so "write a new file and rename it over the old
one" (what editors and sed -i do) is seen as well.
"""

import ctypes
import ctypes.util
import logging
import os
import struct

log = logging.getLogger(__name__)

__virtualname__ = "workday_inotify"

IN_ATTRIB = 0x004
IN_CLOSE_WRITE = 0x008
IN_MOVED_TO = 0x080
IN_CREATE = 0x100
IN_DELETE = 0x200
IN_MOVED_FROM = 0x040
IN_NONBLOCK = 0o4000
IN_CLOEXEC = 0o2000000

# configured mask name -> (kernel bits, reported change)
MASKS = {
    "modify": (IN_CLOSE_WRITE | IN_MOVED_TO, "modify"),
    "create": (IN_CREATE, "create"),
    "delete": (IN_DELETE | IN_MOVED_FROM, "delete"),
    "attrib": (IN_ATTRIB, "attrib"),
}
HEADER = struct.Struct("iIII")


def __virtual__():
    return __virtualname__ if hasattr(os, "set_blocking") and ctypes.util.find_library("c") else False


def _files(config):
    for item in config:
        if isinstance(item, dict) and "files" in item:
            return item["files"] or {}
    return {}


def validate(config):
    if not isinstance(config, list):
        return False, "Configuration for workday_inotify beacon must be a list."
    files = _files(config)
    if not isinstance(files, dict) or not files:
        return False, "Configuration for workday_inotify beacon needs a 'files' dictionary."
    for path, opts in files.items():
        for name in (opts or {}).get("mask", ["modify"]):
            if name not in MASKS:
                return False, "Unknown mask '{}' for {} (use {}).".format(name, path, ", ".join(MASKS))
    return True, "Valid beacon configuration"


def _setup(files):
    libc = ctypes.CDLL(ctypes.util.find_library("c"), use_errno=True)
    fd = libc.inotify_init1(IN_NONBLOCK | IN_CLOEXEC)
    if fd < 0:
        raise OSError(ctypes.get_errno(), "inotify_init1 failed (fs.inotify.max_user_instances reached?)")
    dirs = {}  # directory -> wd
    wanted = {}  # directory -> {file name: wanted changes}
    for path, opts in files.items():
        directory, name = os.path.split(os.path.abspath(path))
        changes = {}
        bits = 0
        for mask in (opts or {}).get("mask", ["modify"]):
            bits |= MASKS[mask][0]
            for bit in range(0, 12):
                if MASKS[mask][0] & (1 << bit):
                    changes[1 << bit] = MASKS[mask][1]
        wanted.setdefault(directory, {})[name] = changes
        dirs[directory] = dirs.get(directory, 0) | bits
    wds = {}
    for directory, bits in dirs.items():
        wd = libc.inotify_add_watch(fd, directory.encode(), bits)
        if wd < 0:
            log.warning("workday_inotify: cannot watch %s: errno %s", directory, ctypes.get_errno())
            continue
        wds[wd] = directory
    return {"fd": fd, "wds": wds, "wanted": wanted, "key": repr(sorted(files.items(), key=str))}


def close():
    state = __context__.pop("workday_inotify", None)
    if state:
        os.close(state["fd"])


def beacon(config):
    files = _files(config)
    state = __context__.get("workday_inotify")
    if state is None or state["key"] != repr(sorted(files.items(), key=str)):
        close()
        state = __context__["workday_inotify"] = _setup(files)
    ret, merged = [], {}
    try:
        data = os.read(state["fd"], 65536)
    except BlockingIOError:
        return ret
    pos = 0
    while pos + HEADER.size <= len(data):
        wd, mask, _cookie, length = HEADER.unpack_from(data, pos)
        name = data[pos + HEADER.size : pos + HEADER.size + length].split(b"\0", 1)[0].decode(errors="replace")
        pos += HEADER.size + length
        directory = state["wds"].get(wd)
        changes = state["wanted"].get(directory, {}).get(name)
        if not changes:
            continue
        path = os.path.join(directory, name)
        hit = [change for bit, change in changes.items() if mask & bit]
        if hit:
            merged.setdefault(path, set()).update(hit)
    for path, hit in merged.items():
        # One event per path and cycle: a rewrite of a file is modify + attrib + delete + create at once. The first change
        # names the event, and every change is also set as a flag.
        first = next(c for c in ("modify", "create", "delete", "attrib") if c in hit)
        event = {"tag": path, "path": path, "change": first}
        event.update({c: True for c in hit})
        ret.append(event)
    return ret
