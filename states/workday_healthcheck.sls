# Fails when the config written by workday_config is missing.
{% set health = salt['workday_health.status']() %}

{% if health.healthy %}
workday_healthy:
  test.succeed_without_changes:
    - name: workday on {{ health.minion }} is healthy (port {{ health.port }}, log {{ health.log_level }})
{% else %}
workday_unhealthy:
  test.fail_without_changes:
    - name: workday on {{ health.minion }} has no config yet, apply workday_service first
{% endif %}
