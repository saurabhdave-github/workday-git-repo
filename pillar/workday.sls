workday:
  port: 8443
  # One directory per minion, so a change on one host is one event (the sim minions share a filesystem).
  config_dir: /tmp/workday/{{ grains['id'] }}
