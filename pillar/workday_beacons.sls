# Beacons are delivered to the minion as pillar. This file is part of the workday git repository, so the Workday
# team owns what its hosts watch. The beacon interval is not set here: the global repository adds it
# (pillar/global_fim.sls), and the masters merge the two lists (pillar_merge_lists).
{% import_yaml 'workday.sls' as workday_file with context %}
{% set dir = workday_file.get('workday', {}).get('config_dir', '/tmp/workday/' ~ grains['id']) %}
beacons:
  inotify:
    - beacon_module: workday_inotify
    - files:
        {{ dir }}/app.conf:
          mask: [modify, create, delete, attrib]
