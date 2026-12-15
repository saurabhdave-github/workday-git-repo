"""
Health helpers for the workday application. Read-only.
"""

import os

__virtualname__ = "workday_health"


def __virtual__():
    return __virtualname__


def config():
    """
    Return the workday pillar.

    CLI Example:

        salt '<minion>' workday_health.config
    """
    return __pillar__.get("workday", {})


def status():
    """
    Report whether the app config exists and carries a port.

    CLI Example:

        salt '<minion>' workday_health.status
    """
    cfg = config()
    path = os.path.join(cfg.get("config_dir", "/tmp/workday"), "app.conf")
    present = os.path.isfile(path)
    return {
        "app": "workday",
        "minion": __grains__.get("id"),
        "config_file": path,
        "config_present": present,
        "port": cfg.get("port"),
        "log_level": __pillar__.get("global_settings", {}).get("log_level"),
        "healthy": present and cfg.get("port") is not None,
    }


def tenants():
    """
    List the tenants declared in pillar.

    CLI Example:

        salt '<minion>' workday_health.tenants
    """
    return config().get("tenants", [])
