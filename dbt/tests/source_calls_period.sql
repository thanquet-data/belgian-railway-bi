-- Each service month has a single published batch and vice versa.
with periods as (
    select batch_id, right(datdep,7) as period,
           bool_or(datdep !~ '^[0-9]{2}[A-Z]{3}[0-9]{4}$'
               or train_no='' or train_serv='' or ptcar_no='') as invalid
    from {{ source('infrabel','active_historical_calls') }}
    group by 1,2
)
select batch_id::text from periods group by batch_id having count(*) > 1 or bool_or(invalid)
union all
select period from periods group by period having count(*) > 1
