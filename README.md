# workday-git-repo

Demo content for the **workday** application: an inotify beacon, the reactor that handles its events, and the pillar that
configures them.

| Path | What it is | Git source |
|---|---|---|
| `states/_beacons/workday_inotify.py` | inotify beacon (ctypes, nothing to install on the minion) | gitfs, root `states` |
| `states/reactor/workday_config_drift.sls` | reactor that handles the beacon event | gitfs, root `states` |
| `states/workday_config.sls` | writes `/tmp/workday/app.conf` from pillar (the file the beacon watches) | gitfs, root `states` |
| `pillar/workday_beacons.sls` | delivers the beacon configuration to the minions; the interval comes from the global repository | git_pillar, root `pillar` |
| `pillar/workday.sls`, `top.sls` | application settings, matched by grain `application:workday` | git_pillar, root `pillar` |
| `reactor/map.conf` | event tag to reactor map, set as `reactor_map` on the gitfs source | gitfs source setting |
