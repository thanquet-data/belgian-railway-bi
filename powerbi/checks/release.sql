-- M5 baseline only, including nested cohorts.
BEGIN READ ONLY;
SET LOCAL search_path = analytics_marts;
with grouped as (
 select point_key, count(*) as n,count(*) filter(where delay_arr>=900) as bad
 from (select * from fct_observations where month_key in (202501,202502)) where arrival_eligible group by point_key
), priority as (
 select * from grouped where n>=10000 and 100*bad>=4*n
)
select ptcarid,longnamefrench,n,bad,sum(n) over(),sum(bad) over()
from priority join dim_point using(point_key) order by bad desc,ptcarid;
select o.month_key,count(*),count(*) filter(where arrival_major) from (select * from fct_observations where month_key in (202501,202502)) o
where arrival_eligible and point_key in (
 select point_key from (select * from fct_observations where month_key in (202501,202502)) group by point_key
 having count(*) filter(where arrival_eligible)>=10000
 and count(*) filter(where arrival_major)*100>=4*count(*) filter(where arrival_eligible))
group by rollup(o.month_key);
select month_key,count(*),count(*) filter(where arrival_eligible),count(*) filter(where arrival_eligible and delay_arr<360),count(*) filter(where arrival_eligible and delay_arr>=900),count(*) filter(where departure_eligible),count(*) filter(where departure_eligible and delay_dep<360),count(distinct point_key) from (select * from fct_observations where month_key in (202501,202502)) group by rollup(month_key);
select month_key,sum(reg),sum(tel),sum(reg_neutr) from (select * from fct_national_monthly where month_key in (202501,202502)) group by rollup(month_key);
select extract(isodow from service_date),arrival_planned_hour,count(*),count(*) filter(where delay_arr>=900),round(100.0*count(*) filter(where delay_arr>=900)/count(*),2) from (select * from fct_observations where month_key in (202501,202502)) where arrival_eligible and (extract(isodow from service_date),arrival_planned_hour) in ((4,2),(1,0)) group by 1,2;
select count(*) filter(where p.ptcarid='220'), count(*) filter(where r.direction_missing), count(*) filter(where service_date=date '2025-01-13'),count(*) filter(where r.relation='EURST' and arrival_eligible),count(*) filter(where p.ptcarid='504' and arrival_eligible),count(*) filter(where p.ptcarid='504' and arrival_major),count(*) filter(where service_date>=date '2025-03-01'),count(*) filter(where arrival_major) from (select * from fct_observations where month_key in (202501,202502)) o join dim_relation r using(relation_key) join dim_point p using(point_key);
select month_key,count(*) from (select * from fct_national_monthly where month_key in (202501,202502)) group by month_key;
ROLLBACK;
