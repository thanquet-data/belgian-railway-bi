-- M5 baseline only, including nested cohorts.
BEGIN READ ONLY;
set local search_path=analytics_marts;
select count(*),count(*) filter(where planned_date_arr<>service_date),count(*) filter(where real_date_arr<>service_date),count(*) filter(where planned_date_arr<>real_date_arr),count(*) filter(where arrival_planned_hour is null) from (select * from fct_observations where month_key in (202501,202502)) where arrival_eligible;
select relation,count(*),round(100*avg((delay_arr>=900)::int),4) rate from (select * from fct_observations where month_key in (202501,202502)) join dim_relation using(relation_key) where arrival_eligible and nullif(trim(relation),'') is not null group by relation having count(*)>=1000 order by avg((delay_arr>=900)::int) desc, count(*) desc, relation limit 10;
select extract(isodow from service_date),arrival_planned_hour,count(*),round(100*avg((delay_arr>=900)::int),3) rate from (select * from fct_observations where month_key in (202501,202502)) where arrival_eligible group by 1,2 order by rate desc limit 4;
select arrival_reported_band,count(*),count(*) filter(where arrival_eligible) from (select * from fct_observations where month_key in (202501,202502)) group by 1;
select service_date,round(100*avg((delay_arr<360)::int) filter(where arrival_eligible),3) ar,round(100*avg((delay_dep<360)::int) filter(where departure_eligible),3) dep from (select * from fct_observations where month_key in (202501,202502)) group by 1 order by ar limit 3;
select count(distinct relation),count(distinct relation_direction),count(*) filter(where direction_missing)
from dim_relation where relation_key in
    (select relation_key from fct_observations where month_key in (202501,202502));
select hours.h, count(o.arrival_planned_hour) as calls
from generate_series(2,4) as hours(h) left join (select * from fct_observations where month_key in (202501,202502)) o
on o.arrival_planned_hour = hours.h group by hours.h order by hours.h;
select count(*) filter(where arrival_major) as major, count(*) as eligible,
       round(100.0*count(*) filter(where arrival_major)/nullif(count(*),0),2) as pct
from (select * from fct_observations where month_key in (202501,202502)) join dim_relation using(relation_key)
where arrival_eligible and relation='TGV';
-- Time Slot Details with all slicers cleared.
select extract(isodow from service_date) as weekday, arrival_planned_hour,
       count(*) as eligible, count(*) filter(where delay_arr >= 900) as major,
       round(100.0 * count(*) filter(where delay_arr >= 900) / count(*), 2) as pct
from (select * from fct_observations where month_key in (202501,202502))
where arrival_eligible
  and (extract(isodow from service_date), arrival_planned_hour) in ((4,2),(1,0))
group by 1,2;
ROLLBACK;
