-- January release evidence. Run as railway_dbt, independently of dbt macros.
begin transaction isolation level repeatable read read only;
set local search_path = analytics_marts, pg_catalog;

select 'month' as grain,count(*),count(distinct month_key) from dim_month
union all select 'date',count(*),count(distinct calendar_date) from dim_date
union all select 'point',count(*),count(distinct point_key) from dim_point
union all select 'relation',count(*),count(distinct relation_key) from dim_relation
union all select 'national',count(*),count(distinct month_key) from fct_national_monthly;

select count(*) as source_identity_errors
from raw.active_historical_calls h full join fct_observations f using(batch_id,part,row_no)
left join dim_relation r on r.relation_key=f.relation_key
where h.batch_id is null or f.observation_key is null
   or (h.train_serv,h.relation,h.relation_direction,h.ptcar_no) is distinct from
      (r.train_serv,r.relation,r.relation_direction,f.ptcar_no);

select (select count(*) from raw.active_historical_calls) raw_calls,
       (select count(*) from raw.active_national_monthly) raw_national,
       (select count(*) from raw.active_operational_points) raw_points,
       (select count(*) from dim_point) points,
       (select count(*) from dim_relation) relations,
       (select count(*) from dim_relation where direction_missing) missing_directions,
       (select count(*) from dim_month) months,
       count(*) days, min(calendar_date), max(calendar_date) from dim_date;

select count(*) joined_rows, count(distinct f.observation_key) unique_calls,
       count(distinct f.ptcar_no) measured_points, count(distinct p.batch_id) snapshots,
       min(p.snapshot_date) capture, count(*) filter(where p.ptcarid is distinct from f.ptcar_no
          or d.calendar_date is null or m.month_key is null or r.relation_key is null) broken_links,
       count(*) filter(where f.month_key<>202501) outside_january,
       count(*) filter(where f.service_date=date '2025-01-13') jan13,
       count(*) filter(where date '2025-02-01' in (real_date_arr,real_date_dep)) feb_events
from fct_observations f
left join dim_date d on d.calendar_date=f.service_date
left join dim_month m on m.month_key=f.month_key
left join dim_relation r on r.relation_key=f.relation_key
left join dim_point p on p.point_key=f.point_key;

-- Recompute independently from the typed timestamps then compare fact flags.
with events as (
    select side, delay, extract(epoch from actual-planned) as elapsed,
           eligible, under_six, major, gap
    from fct_observations cross join lateral (values
        ('arr',delay_arr,actual_arrival_at,planned_arrival_at,arrival_eligible,
         arrival_under_six_minutes,arrival_major,arrival_gap_seconds),
        ('dep',delay_dep,actual_departure_at,planned_departure_at,departure_eligible,
         departure_under_six_minutes,departure_major,departure_gap_seconds)
    ) e(side,delay,actual,planned,eligible,under_six,major,gap)
    where month_key=202501
)
select side, count(delay-elapsed) as paired,
       count(*) filter(where elapsed is not null and delay<360) as under_six_n,
       count(*) filter(where elapsed is not null and delay>=900) as major_n,
       sum(delay) filter(where elapsed is not null and delay>0) as positive_seconds,
       count(*) filter(where elapsed is not null and delay>0) as positive_n,
       count(*) filter(where delay<>elapsed) divergent,
       count(*) filter(where delay-elapsed=50) plus50,
       count(*) filter(where delay is not null and elapsed is null) no_clock,
       count(*) filter(where eligible is distinct from (delay-elapsed is not null)
         or gap is distinct from delay-elapsed
         or under_six is distinct from (case when elapsed is not null then delay<360 end)
         or major is distinct from (case when elapsed is not null then delay>=900 end)) errors
from events group by side order by side;

select m.month_key,count(n.month_key) national_rows,min(reg) reg,min(tel) tel,
       min(reg_neutr) neutralized,round(min(regelmaat),2) published,
       round(min(regelmaatneutralisatie),2) published_neutralized
from dim_month m left join fct_national_monthly n using(month_key)
group by m.month_key order by 1;
commit;
