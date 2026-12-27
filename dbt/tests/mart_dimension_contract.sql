with days as (
    select min(calendar_date) lo, max(calendar_date) hi, count(*) n from {{ ref('dim_date') }}
), months as (
    select min(month_start) lo, max(month_start) hi, count(*) n from {{ ref('dim_month') }}
)
select 'days' as problem from days where n=0 or hi-lo+1 <> n
union all
select 'months' from months where n=0 or n <> (select count(*) from generate_series(lo::timestamp,hi::timestamp,interval '1 month'))
union all
select 'point' from {{ ref('dim_point') }}
having count(*)=0 or count(distinct ptcarid)<>count(*) or bool_or(batch_id <> {{ selected_points_id() }}
    or snapshot_date <> date '{{ var("operational_points_snapshot") }}')
union all
select 'relation' from {{ ref('dim_relation') }}
group by train_serv, relation, relation_direction
having count(*)<>1 or bool_or(direction_missing is distinct from (nullif(trim(relation_direction),'') is null))
union all
select 'month key' from {{ ref('dim_month') }} where month_key <> to_char(month_start,'YYYYMM')::int or extract(day from month_start)<>1
