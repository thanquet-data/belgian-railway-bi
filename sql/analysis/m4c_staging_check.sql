-- Run as railway_dbt in a fresh read-only session.
begin transaction isolation level repeatable read read only;
select (select count(*) from analytics.stg_historical_calls) as calls,
       (select count(*) from analytics.stg_national_monthly) as months,
       (select count(*) from analytics.stg_operational_points) as points;

select count(distinct service_date) as days,
       count(*) filter(where delay_arr<0) as early_arrivals,
       count(*) filter(where delay_dep<0) as early_departures,
       count(*) filter(where service_date between date '2025-01-01' and date '2025-01-31'
                     and (actual_arrival_at::date=date '2025-02-01'
                       or actual_departure_at::date=date '2025-02-01')) as feb_rows,
       count(*) filter(where delay_arr is not null and
         (actual_arrival_at is null or planned_arrival_at is null)) as incomplete_arrivals,
       count(*) filter(where delay_dep is not null and
         (actual_departure_at is null or planned_departure_at is null)) as incomplete_departures,
       count(*) filter(where delay_arr<>extract(epoch from actual_arrival_at-planned_arrival_at)) as arrival_gaps,
       count(*) filter(where delay_dep<>extract(epoch from actual_departure_at-planned_departure_at)) as departure_gaps
from analytics.stg_historical_calls;

select batch_id, snapshot_date, count(distinct ptcarid),count(latitude),count(longitude)
from analytics.stg_operational_points group by 1,2;
select reporting_month,reg,tel,regelmaat,reg_neutr,regelmaatneutralisatie,reg_ytd,tel_ytd,regelmaat_ytd
from analytics.stg_national_monthly;
select table_name, count(*) as columns,
       count(*) filter(where data_type='timestamp without time zone') as timestamps,
       count(*) filter(where data_type='date') as dates,
       count(*) filter(where data_type='time without time zone') as clocks
from information_schema.columns where table_schema='analytics' group by 1 order by 1;
commit;
