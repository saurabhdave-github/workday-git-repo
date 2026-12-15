# One check per tenant listed in pillar.
{% for tenant in salt['pillar.get']('workday:tenants', []) %}
workday_tenant_{{ tenant }}:
  test.succeed_without_changes:
    - name: tenant {{ tenant }} is declared for workday
{% endfor %}
