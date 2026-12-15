# Simulated service: records the desired state in a marker file.
include:
  - workday_config

workday_service_marker:
  file.managed:
    - name: /tmp/workday/service.state
    - contents: running
    - require:
      - file: workday_config_file
