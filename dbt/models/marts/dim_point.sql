{{ config(materialized='table', schema='marts') }}

select {{ point_id('batch_id','ptcarid') }} as point_key, p.*
from {{ ref('stg_operational_points') }} p
