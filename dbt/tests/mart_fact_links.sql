with span as (
    select min(calendar_date) lo, max(calendar_date) hi from {{ ref('dim_date') }}
)
select observation_key
from {{ ref('fct_observations') }} f cross join span
left join {{ ref('dim_month') }} m using (month_key)
left join {{ ref('dim_relation') }} r using (relation_key)
left join {{ ref('dim_point') }} p using (point_key)
where m.month_start is distinct from date_trunc('month',f.service_date)::date
   or service_date is null or r.relation_key is null
   or f.point_matched is distinct from (p.ptcarid is not null)
   or (f.point_key is not null and (p.point_key is null or p.ptcarid is distinct from f.ptcar_no))
   or least(service_date,planned_date_arr,planned_date_dep,real_date_arr,real_date_dep)<lo
   or greatest(service_date,planned_date_arr,planned_date_dep,real_date_arr,real_date_dep)>hi
{% for side,s in [('arrival','arr'),('departure','dep')] %}
   or {{ side }}_under_six_minutes is distinct from
      (case when {{ side }}_eligible then delay_{{ s }} <= 359 end)
   or {{ side }}_major is distinct from
      (case when {{ side }}_eligible then delay_{{ s }} > 899 end)
{% endfor %}
