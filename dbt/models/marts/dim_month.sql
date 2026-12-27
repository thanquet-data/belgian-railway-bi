{{ config(materialized='table', schema='marts') }}

with months as (
    select calendar_date as d from {{ ref('dim_date') }}
    union all
    select reporting_month from {{ ref('stg_national_monthly') }}
), bounds as (
    select date_trunc('month', min(d)::timestamp) as lo, max(d)::timestamp as hi from months
)
select {{ month_id('d') }} as month_key, d::date as month_start,
       extract(year from d)::int as year, extract(quarter from d)::int as quarter,
       extract(month from d)::int as month, to_char(d, 'YYYY-MM') as month_label
from bounds cross join lateral generate_series(lo, hi, interval '1 month') as series(d)
