{{ config(tags=['baseline_2025_01']) }}
select 'dates' as problem from {{ ref('dim_date') }}
where calendar_date between date '2025-01-01' and date '2025-02-01' having count(*)<>32
union all
select 'points' from {{ ref('dim_point') }} having count(*)<>1359
union all
select 'relations' from (
    select distinct train_serv, relation, relation_direction from {{ ref('stg_historical_calls') }}
    where service_date between date '2025-01-01' and date '2025-01-31'
) j left join {{ ref('dim_relation') }} r on encode(convert_to(jsonb_build_array(j.train_serv,j.relation,j.relation_direction)::text,'UTF8'),'hex') = r.relation_key
having count(r.relation_key)<>282 or count(*)<>282
