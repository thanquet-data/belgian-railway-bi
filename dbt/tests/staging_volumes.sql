{% for name in ['historical_calls','national_monthly','operational_points'] %}
select '{{ name }}' as mismatch
where (select count(*) from {{ ref('stg_' ~ name) }}) <>
      (select count(*) from {{ source('infrabel', 'active_' ~ name) }}
       {% if name == 'operational_points' %} where batch_id={{ selected_points_id() }} {% endif %})
{% if not loop.last %}union all{% endif %}
{% endfor %}
