{{ config(tags=['baseline_2025_01']) }}
-- Restrict each check to its release. Additional months may coexist.
select 'historical' as mismatch
from {{ source('infrabel','active_historical_calls') }}
where right(datdep,7)='JAN2025' or batch_id='fe92e716-01c7-4921-93b0-2ffbd3952f7d'
having count(*) <> 1965004 or count(distinct datdep) <> 31
    or bool_or(batch_id <> 'fe92e716-01c7-4921-93b0-2ffbd3952f7d' or right(datdep,7)<>'JAN2025')
union all
select 'national' from {{ source('infrabel','active_national_monthly') }}
where payload->>'maand'='2025-01' or batch_id='be7be41e-5904-4705-af08-1f9f85a701e7'
having count(*) <> 1 or bool_or(batch_id <> 'be7be41e-5904-4705-af08-1f9f85a701e7'
    or payload->>'maand' is distinct from '2025-01')
union all
select 'points' from {{ source('infrabel','active_operational_points') }}
where batch_id={{ selected_points_id() }}
having count(*) <> 1359
