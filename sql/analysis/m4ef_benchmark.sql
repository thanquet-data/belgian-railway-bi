-- Execute separately in the same read-only session. Compare results and elapsed times.
select relname, pg_total_relation_size(oid) as bytes
from pg_class where relnamespace='analytics_marts'::regnamespace and relkind='r' order by 1;

select min(calendar_date),max(calendar_date),
    (select count(*) from analytics_marts.dim_relation where direction_missing) missing_directions
from analytics_marts.dim_date;

select month_key,reg,tel,regelmaat,reg_neutr,regelmaatneutralisatie,reg_ytd,tel_ytd,regelmaat_ytd
from analytics_marts.fct_national_monthly;

select service_date,count(*),count(*) filter(where arrival_eligible),
       count(*) filter(where arrival_eligible and delay_arr<360)
from analytics_intermediate.int_call_context group by 1 order by 1;

select service_date,count(*),count(*) filter(where arrival_eligible),
       count(*) filter(where arrival_under_six_minutes)
from analytics_marts.fct_observations group by 1 order by 1;

select ptcar_no,count(*),count(*) filter(where departure_eligible and delay_dep>=900)
from analytics_intermediate.int_call_context
where service_date=date '2025-01-13' group by 1 order by 1;

select ptcar_no,count(*),count(*) filter(where departure_major)
from analytics_marts.fct_observations
where service_date=date '2025-01-13' group by 1 order by 1;
