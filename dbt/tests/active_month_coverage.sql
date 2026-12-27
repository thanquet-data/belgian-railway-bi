-- One national record and every service day for each released month.
-- Event timestamps may cross a month boundary and are intentionally excluded.
with calls as (
    select date_trunc('month', service_date)::date as month_start,
           count(distinct service_date) as days, count(distinct batch_id) as batches
    from {{ ref('stg_historical_calls') }} group by 1
), national as (
    select reporting_month as month_start, count(*) as records
    from {{ ref('stg_national_monthly') }} group by 1
)
select month_start from calls full join national using(month_start)
where records is distinct from 1 or batches is distinct from 1
   or days is distinct from ((month_start + interval '1 month')::date - month_start)
union all
select null::date where not exists (select from calls)
