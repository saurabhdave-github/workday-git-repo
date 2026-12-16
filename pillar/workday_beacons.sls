# Beacons are delivered to the minion as pillar. This file is part of the workday git repository, so the Workday
# team owns what its hosts watch. The interval comes from the company-wide defaults (global_fim, order 50, rendered first).
{% set fim = pillar.get('global_fim', {}) %}
{% set dir = pillar.get('workday', {}).get('config_dir', '/tmp/workday/' ~ grains['id']) %}
beacons:
  inotify:
    - beacon_module: workday_inotify
    - files:
        {{ dir }}/app.conf:
          mask: {{ fim.get('mask', ['modify', 'create', 'delete', 'attrib']) }}
    - interval: {{ fim.get('interval', 5) }}
