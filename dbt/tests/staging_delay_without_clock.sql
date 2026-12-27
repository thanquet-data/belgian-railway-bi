{{ config(severity='warn') }}
-- Preserve these records. No delay imputation or journey inference.
select observation_key
from {{ ref('stg_historical_calls') }}
where (delay_arr is not null and (actual_arrival_at is null or planned_arrival_at is null))
   or (delay_dep is not null and (actual_departure_at is null or planned_departure_at is null))
