# workday-git-repo

Demo content for the **workday** application.

| Use | Git source settings |
|---|---|
| `gitfs` | root directory `states` (states and `_modules`), assigned to the workday master |
| `git_pillar` | root directory `pillar`, assigned to the workday master |

Pillar `workday` is matched to minions by the grain `application:workday`.
The pillar file `workday_overrides` overrides global_settings:log_level.

Try: `salt '<minion>' saltutil.sync_modules`, then `salt '<minion>' workday_health.status`
and `salt '<minion>' state.apply workday_healthcheck`.
