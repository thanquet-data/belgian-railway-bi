{{ config(materialized='table', schema='marts') }}

-- depends_on: {{ ref('dim_month') }}
select {{ month_id('reporting_month') }} as month_key, n.*
from {{ ref('stg_national_monthly') }} n
