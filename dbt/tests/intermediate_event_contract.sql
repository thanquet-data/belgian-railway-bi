-- Materialize only the narrow projections used here to avoid expanding
-- staging timestamp expressions for every repeated reference.
{% for event, short in [('arrival','arr'),('departure','dep')] %}
{% if not loop.first %}union all{% endif %}
(
with e as materialized (
    select row_no, delay_{{ short }} as p, {{ event }}_recalculated_seconds as c,
        planned_{{ event }}_at as plan, actual_{{ event }}_at as actual,
        {{ event }}_has_plan as planned, {{ event }}_has_actual as observed,
        {{ event }}_has_reported_delay as supplied,
        {{ event }}_measurable as measurable, {{ event }}_eligible as eligible,
        {{ event }}_status as status, {{ event }}_incomplete as incomplete,
        {{ event }}_recalculation_impossible as impossible,
        {{ event }}_gap_seconds as gap, {{ event }}_agrees as agrees,
        {{ event }}_reported_band as published_band, {{ event }}_recalculated_band as elapsed_band
    from {{ ref('int_call_events') }}
)
select '{{ event }}' as side, row_no from e
where planned is distinct from (plan is not null)
   or observed is distinct from (actual is not null)
   or supplied is distinct from (p is not null)
   or measurable is distinct from (planned and observed)
   or impossible is distinct from (c is null)
   or eligible is distinct from (p is not null and c is not null)
   or (status='eligible') is distinct from eligible
   or (status='missing_reported_delay') is distinct from (measurable and not supplied)
   or (status='incomplete_timestamps') is distinct from incomplete
   or (status='no_event_data') is distinct from (not supplied and not measurable and not incomplete)
   or c is distinct from extract(epoch from actual) - extract(epoch from plan)
   or gap is distinct from p-c
   or agrees is distinct from (p=c)
   {% for val,label in [('p','published_band'),('c','elapsed_band')] %}
   or {{ label }} is distinct from coalesce(
       (array['early','exact','slight','significant','major'])
       [1 + width_bucket({{ val }}::bigint,array[0,1,360,900]::bigint[])], 'missing')
   {% endfor %}
)
{% endfor %}
