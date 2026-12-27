{{ config(tags=['baseline_2025_01']) }}
select 'context' as problem
from {{ ref('int_call_context') }}
where service_date between date '2025-01-01' and date '2025-01-31'
having count(*) <> 1965004 or count(distinct ptcarid) <> 628
   or count(*) filter(where is_jan13_alternative_service_day) <> 15502
   or count(*) filter(where actual_arrival_at::date=date '2025-02-01'
                         or actual_departure_at::date=date '2025-02-01') <> 355
