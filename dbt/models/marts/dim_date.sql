{{ config(materialized='table', schema='marts') }}

with bounds as (
    select min(least(service_date, planned_date_arr, planned_date_dep, real_date_arr, real_date_dep)) as first_day,
           max(greatest(service_date, planned_date_arr, planned_date_dep, real_date_arr, real_date_dep)) as last_day
    from {{ ref('stg_historical_calls') }}
), days as (
    select first_day + i as calendar_date
    from bounds cross join lateral generate_series(0, last_day - first_day) as series(i)
)
select calendar_date,
    {% for field in ['year','quarter','month','isoyear','week','isodow'] %}
    extract({{ field }} from calendar_date)::int as {{ field }},
    {% endfor %}
    extract(isodow from calendar_date) >= 6 as is_weekend
from days
