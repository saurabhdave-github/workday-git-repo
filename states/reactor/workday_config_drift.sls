# Remediate: someone changed Workday's app.conf, so re-apply the state that owns it from the pillar.
# The state only writes the file when it differs, so the write does not raise another event: the loop ends.
{% if data.get('change') in ('modify', 'create', 'delete', 'attrib') %}
restore_workday_config:
  local.state.apply:
    - tgt: {{ data['id'] }}
    - arg:
      - workday.workday_config
    - kwarg:
        queue: True
{% endif %}
