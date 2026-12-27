{{ config(tags=['baseline_2025_01']) }}
select 'calls' as mismatch
from {{ ref('stg_historical_calls') }}
-- Service month controls membership even for overnight February events.
where service_date >= date '2025-01-01' and service_date < date '2025-02-01'
having count(*) <> 1965004 or count(distinct service_date) <> 31
   or count(*) filter(where batch_id='fe92e716-01c7-4921-93b0-2ffbd3952f7d') <> 1965004
   or min(service_date) <> date '2025-01-01' or max(service_date) <> date '2025-01-31'
   or count(*) filter (where delay_arr < 0) <> 500067
   or count(*) filter (where delay_dep < 0) <> 333970
   or count(*) filter (where delay_arr = 0) <> 18981
   or count(*) filter (where delay_dep = 0) <> 27013
   or count(*) filter (where delay_arr is null) <> 95940
   or count(*) filter (where delay_dep is null) <> 95773
   or count(*) filter (where actual_arrival_at::date=date '2025-02-01'
                         or actual_departure_at::date=date '2025-02-01') <> 355
union all
select 'national' from {{ ref('stg_national_monthly') }}
where reporting_month=date '2025-01-01' and tel=115021 and reg=105054
  and reg_neutr=107705 and round(regelmaat,2)=91.33 and round(regelmaatneutralisatie,2)=93.64
having count(*) <> 1
union all
select 'points' from {{ ref('stg_operational_points') }}
where snapshot_date=date '2026-12-26' and latitude is not null and longitude is not null
having count(*) <> 1359
