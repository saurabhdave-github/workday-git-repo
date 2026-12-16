# Writes the workday configuration from pillar. Only touches /tmp/workday.
{% set app = salt['pillar.get']('workday', {}) %}
{% set log_level = salt['pillar.get']('global_settings:log_level', 'info') %}

workday_config_dir:
  file.directory:
    - name: {{ app.get('config_dir', '/tmp/workday') }}
    - mode: '0755'
    - makedirs: True

workday_config_file:
  file.managed:
    - name: {{ app.get('config_dir', '/tmp/workday') }}/app.conf
    - mode: '0644'
    - contents: |
        port={{ app.get('port') }}
        log_level={{ log_level }}
        owner={{ salt['pillar.get']('global_settings:owner', 'unknown') }}
    - require:
      - file: workday_config_dir
