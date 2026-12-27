-- Compare every provenance triple and service day, including unmatched sides.
select coalesce(s.observation_key,f.observation_key) as issue
from {{ ref('stg_historical_calls') }} s
full join {{ ref('fct_observations') }} f using (batch_id,part,row_no)
where f.observation_key is distinct from s.observation_key
   or f.service_date is distinct from s.service_date
   or f.delay_arr is distinct from s.delay_arr or f.delay_dep is distinct from s.delay_dep
   or f.relation_key is distinct from {{ relation_id() }}
   or f.ptcar_no is distinct from s.ptcar_no
