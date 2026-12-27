-- Independent staging benchmark. Two event populations, never pooled.
begin transaction isolation level repeatable read read only;
with events as materialized (
    select side, reported, extract(epoch from actual)::bigint - extract(epoch from planned)::bigint as elapsed,
           planned is null as no_plan, actual is null as no_actual, thop1_cod
    from analytics.stg_historical_calls
    cross join lateral (values
        ('arr',delay_arr,planned_arrival_at,actual_arrival_at),
        ('dep',delay_dep,planned_departure_at,actual_departure_at)
    ) e(side,reported,planned,actual)
    where service_date between date '2025-01-01' and date '2025-01-31'
), eligible as materialized (
    select side, reported, elapsed, reported-elapsed as gap, thop1_cod,
        width_bucket(reported::bigint,array[0,1,360,900]::bigint[]) as b1,
        width_bucket(elapsed,array[0,1,360,900]::bigint[]) as b2
    from events where reported is not null and elapsed is not null
)
select 'population',side,concat(no_plan,'/',no_actual,'/',reported is null),count(*)
from events group by 2,3
union all
select 'matrix',side,concat(b1,'->',b2),count(*) from eligible group by 2,3
union all
select 'gap',side,gap::text,count(*) from eligible group by side,gap
union all
select 'code',side,concat(gap,'/',thop1_cod),count(*) from eligible
where gap in (1,50,51) group by 2,3
order by 1,2,4 desc;
-- Exploratory file edges only. No journey IDs assigned.
with edges as (
    select *, min(row_no) over g as first_pos, max(row_no) over g as last_pos
    from analytics.stg_historical_calls
    where service_date between date '2025-01-01' and date '2025-01-31'
    window g as (partition by batch_id,part,service_date,train_serv,train_no)
)
select count(*) filter(where row_no=first_pos),count(*) filter(where first_pos=last_pos),
       count(*) filter(where planned_time_arr is null and row_no=first_pos),
       count(*) filter(where planned_time_dep is null and row_no=last_pos),
       count(*) filter(where planned_time_arr is null and row_no<>first_pos),
       count(*) filter(where planned_time_dep is null and row_no<>last_pos)
from edges;
commit;
