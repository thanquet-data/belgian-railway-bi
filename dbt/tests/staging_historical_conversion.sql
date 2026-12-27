-- Evaluate every typed field. Nullability must follow the individual source fields.
select s.observation_key
from {{ ref('stg_historical_calls') }} s
left join {{ source('infrabel','active_historical_calls') }} r using(batch_id,part,row_no)
where r.batch_id is null
   or s.delay_arr is distinct from nullif(r.delay_arr,'')::integer
   or s.delay_dep is distinct from nullif(r.delay_dep,'')::integer
   or s.train_no is distinct from r.train_no or s.ptcar_no is distinct from r.ptcar_no
   or s.thop1_cod is distinct from r.thop1_cod or s.circ_typ is distinct from r.circ_typ
{% for kind in ['real','planned'] %}
{% for event in ['arr','dep'] %}
   or (s.{{ kind }}_date_{{ event }} is null) <> (nullif(r.{{ kind }}_date_{{ event }},'') is null)
   or (s.{{ kind }}_time_{{ event }} is null) <> (nullif(r.{{ kind }}_time_{{ event }},'') is null)
{% endfor %}
{% endfor %}
