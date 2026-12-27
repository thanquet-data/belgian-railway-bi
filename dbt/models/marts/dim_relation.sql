{{ config(materialized='table', schema='marts') }}

with labels as (
    select distinct train_serv, relation, relation_direction
    from {{ ref('stg_historical_calls') }}
)
select {{ relation_id() }} as relation_key, labels.*,
       nullif(btrim(relation_direction), '') is null as direction_missing
from labels
