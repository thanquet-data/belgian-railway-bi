-- Independent checks using published seconds and eligibility, January-February release.
select month_key, count(*), count(distinct service_date), count(distinct point_key),
 count(*) filter(where arrival_eligible),
 count(*) filter(where arrival_eligible and delay_arr<360),
 count(*) filter(where arrival_eligible and delay_arr>=900),
 round(avg(delay_arr) filter(where arrival_eligible and delay_arr>0)/60,6),
 count(*) filter(where arrival_agrees is false),
 count(*) filter(where departure_eligible),
 count(*) filter(where departure_eligible and delay_dep<360),
 count(*) filter(where departure_eligible and delay_dep>=900),
 round(avg(delay_dep) filter(where departure_eligible and delay_dep>0)/60,6),
 count(*) filter(where departure_agrees is false),
 count(*) filter(where arrival_status='incomplete_timestamps' or departure_status='incomplete_timestamps'),
 count(*) filter(where point_matched is false)
from analytics_marts.fct_observations group by rollup(month_key) order by month_key;
select month_key,sum(tel),sum(reg),sum(reg_neutr)
from analytics_marts.fct_national_monthly group by rollup(month_key) order by month_key;
select count(*) filter(where p.ptcarid='220'), count(*) filter(where r.direction_missing),
 count(*) filter(where service_date=date '2025-01-13')
from analytics_marts.fct_observations o join analytics_marts.dim_relation r using(relation_key)
join analytics_marts.dim_point p using(point_key);
