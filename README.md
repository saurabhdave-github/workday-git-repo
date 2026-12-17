# workday-git-repo

Demo content for the **workday** application: an inotify beacon, the reactor that handles its events, and the pillar that
configures them.

| Path | What it is | Git source |
|---|---|---|
| `states/reactor/workday_config_drift.sls` | reactor that handles the beacon event | gitfs, root `states`, mount point `workday` |
| `states/workday_config.sls` | writes `/tmp/workday/app.conf` from pillar (the file the beacon watches) | gitfs, root `states`, mount point `workday` |
| `pillar/workday_beacons.sls` | delivers the beacon configuration to the minions; the interval comes from the global repository | git_pillar, root `pillar` |
| `pillar/workday.sls`, `top.sls` | application settings, matched by grain `application:workday` | git_pillar, root `pillar` |
| `reactor/map.conf` | event tag to reactor map, set as `reactor_map` on the gitfs source | gitfs source setting |

## Mount point

The gitfs source of this repository has the mount point `workday`, so RaaS can show which source serves each file.
The states are therefore addressed with the prefix: `state.apply workday.workday_config`, `salt://workday/reactor/workday_config_drift.sls`.

The inotify beacon module (`_beacons/workday_inotify.py`) is not here: Salt looks for `_beacons` at the root of the
environment, which a mount point moves. It lives in the shared `global-git-repo` (`states/_beacons/`), served without a mount point.
