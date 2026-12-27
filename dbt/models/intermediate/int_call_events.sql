{{ config(materialized='view', schema='intermediate') }}

-- Each event uses its own dates, including overnight services.
{% set sides = [('arrival','arr'), ('departure','dep')] %}
with measured as (
    select s.*
    {% for event, short in sides %}
        , planned_{{ event }}_at is not null as {{ event }}_has_plan
        , actual_{{ event }}_at is not null as {{ event }}_has_actual
        , delay_{{ short }} is not null as {{ event }}_has_reported_delay
        , planned_{{ event }}_at is not null and actual_{{ event }}_at is not null
            as {{ event }}_measurable
        , {{ elapsed_seconds('actual_' ~ event ~ '_at', 'planned_' ~ event ~ '_at') }}
            as {{ event }}_recalculated_seconds
        , extract(hour from planned_{{ event }}_at)::integer as {{ event }}_planned_hour
        , extract(hour from actual_{{ event }}_at)::integer as {{ event }}_actual_hour
    {% endfor %}
    from {{ ref('stg_historical_calls') }} s
)
select m.*
{% for event, short in sides %}
    , not {{ event }}_measurable as {{ event }}_recalculation_impossible
    , not {{ event }}_measurable and (
        planned_date_{{ short }} is not null or planned_time_{{ short }} is not null
        or real_date_{{ short }} is not null or real_time_{{ short }} is not null
        or {{ event }}_has_reported_delay
      ) as {{ event }}_incomplete
    , {{ event }}_measurable and {{ event }}_has_reported_delay as {{ event }}_eligible
    , case
        when {{ event }}_measurable and {{ event }}_has_reported_delay then 'eligible'
        when {{ event }}_measurable then 'missing_reported_delay'
        when planned_date_{{ short }} is null and planned_time_{{ short }} is null
         and real_date_{{ short }} is null and real_time_{{ short }} is null
         and not {{ event }}_has_reported_delay then 'no_event_data'
        else 'incomplete_timestamps'
      end as {{ event }}_status
    , delay_{{ short }} - {{ event }}_recalculated_seconds as {{ event }}_gap_seconds
    , delay_{{ short }} = {{ event }}_recalculated_seconds as {{ event }}_agrees
    , {{ delay_band('delay_' ~ short) }} as {{ event }}_reported_band
    , {{ delay_band(event ~ '_recalculated_seconds') }} as {{ event }}_recalculated_band
{% endfor %}
from measured m
