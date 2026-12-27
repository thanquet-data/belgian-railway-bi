-- Both models must retain every input position exactly once.
with lineage as (
    select batch_id,part,row_no,1 as layer from {{ ref('stg_historical_calls') }}
    union all
    select batch_id,part,row_no,2 from {{ ref('int_call_events') }}
    union all
    select batch_id,part,row_no,3 from {{ ref('int_call_context') }}
)
select batch_id,part,row_no from lineage
group by 1,2,3
having count(*) <> 3 or count(distinct layer) <> 3
