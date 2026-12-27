{{ config(materialized='view') }}

select
    batch_id, part, row_no,
    nullif(payload->>'jaar','')::integer as reporting_year,
    (nullif(payload->>'maand','') || '-01')::date as reporting_month,
    nullif(payload->>'regelmaat','')::numeric as regelmaat,
    nullif(payload->>'tel','')::bigint as tel,
    nullif(payload->>'reg','')::bigint as reg,
    nullif(payload->>'min_rt','')::bigint as min_rt,
    nullif(payload->>'regelmaatneutralisatie','')::numeric as regelmaatneutralisatie,
    nullif(payload->>'reg_neutr','')::bigint as reg_neutr,
    nullif(payload->>'tel_ytd','')::bigint as tel_ytd,
    nullif(payload->>'reg_ytd','')::bigint as reg_ytd,
    nullif(payload->>'regelmaat_ytd','')::numeric as regelmaat_ytd
from {{ source('infrabel', 'active_national_monthly') }}
