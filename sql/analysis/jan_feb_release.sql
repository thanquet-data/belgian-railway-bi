-- January and February release. NULL grouping keys are period totals.
begin transaction isolation level repeatable read read only;
set local search_path = analytics_marts, pg_catalog;

select m.month_key, count(n.month_key) national_rows, sum(reg), sum(tel), sum(reg_neutr),
       round(100.0*sum(reg)/nullif(sum(tel),0),6) as official_ratio,
       round(100.0*sum(reg_neutr)/nullif(sum(tel),0),6) as neutralized_ratio,
       max(reg_ytd) filter(where n.month_key=202502) as feb_ytd_reg,
       max(tel_ytd) filter(where n.month_key=202502) as feb_ytd_tel,
       max(regelmaat_ytd) filter(where n.month_key=202502) as feb_ytd_pct
from dim_month m left join fct_national_monthly n using(month_key)
where m.month_key between 202501 and 202503
group by rollup(m.month_key) order by 1;

select min(calendar_date),max(calendar_date),count(*),count(distinct calendar_date),
       (select count(*) from dim_point), (select count(distinct batch_id) from dim_point),
       (select min(snapshot_date) from dim_point), (select count(*) from dim_relation),
       (select count(*) from dim_relation where direction_missing),
       (select count(*) from dim_month), (select count(*) from fct_national_monthly)
from dim_date;

select count(*) joined, count(distinct f.observation_key) distinct_calls,
       count(distinct service_date) service_days,count(distinct ptcar_no) measured_ids,
       count(*) filter(where d.calendar_date is null or p.ptcarid is distinct from f.ptcar_no
          or m.month_key is null or r.relation_key is null) broken
from fct_observations f
left join dim_date d on d.calendar_date=f.service_date
left join dim_month m on m.month_key=f.month_key
left join dim_relation r on r.relation_key=f.relation_key
left join dim_point p on p.point_key=f.point_key;

-- Count events per side and observations once, even when both clocks are missing.
with x as (
    select month_key,observation_key,delay_arr a,delay_dep d,
           extract(epoch from actual_arrival_at-planned_arrival_at) ca,
           extract(epoch from actual_departure_at-planned_departure_at) cd
    from fct_observations where month_key in (202501,202502)
)
select month_key,count(*) calls,count(a-ca) arrivals,
       count(*) filter(where ca is not null and a<360) a_under,
       count(*) filter(where ca is not null and a>=900) a_major,
       sum(a) filter(where ca is not null and a>0) positive_s,
       count(*) filter(where ca is not null and a>0) positives,
       count(d-cd) departures,
       count(*) filter(where cd is not null and d<360) d_under,
       count(*) filter(where cd is not null and d>=900) d_major,
       count(*) filter(where a<>ca) a_gap,count(*) filter(where d<>cd) d_gap,
       count(*) filter(where a-ca=50) a50,count(*) filter(where d-cd=50) d50,
       count(a) filter(where ca is null) a_missing,count(d) filter(where cd is null) d_missing,
       count(distinct observation_key) filter(where (a is not null and ca is null)
           or (d is not null and cd is null)) affected
from x group by rollup(month_key) order by 1;

select relname,pg_total_relation_size(oid) bytes
from pg_class where relnamespace='analytics_marts'::regnamespace and relkind='r' order by 1;
commit;
