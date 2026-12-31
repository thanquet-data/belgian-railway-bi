-- Monthly official counts and published rates
select month_key%100,tel,reg,reg_neutr,regelmaat::float,regelmaatneutralisatie::float
from fct_national_monthly where month_key between 202501 and 202512 order by 1;

select point_key,coalesce(longnamefrench,longnamedutch,'Point')||' ['||ptcarid||']',
longitude::float,latitude::float from dim_point;

select relation_key,relation,relation_direction from dim_relation;

-- Daily totals and daily relation/direction slices
select service_date::text,relation_key,count(*),
count(*) filter(where arrival_eligible),count(*) filter(where arrival_under_six_minutes),
count(*) filter(where arrival_major),count(*) filter(where departure_eligible),
count(*) filter(where departure_under_six_minutes),count(*) filter(where departure_major),
sum(delay_arr) filter(where arrival_eligible and delay_arr>0),
count(*) filter(where arrival_eligible and delay_arr>0),
count(*) filter(where arrival_reported_band='early'),
count(*) filter(where arrival_reported_band='exact'),
count(*) filter(where arrival_reported_band='slight'),
count(*) filter(where arrival_reported_band='significant'),
count(*) filter(where arrival_reported_band='major'),
count(*) filter(where arrival_reported_band='missing')
from fct_observations where month_key between 202501 and 202512
group by grouping sets ((service_date),(service_date,relation_key));

select month_key%100,relation_key,point_key,count(*),
count(*) filter(where arrival_eligible),count(*) filter(where arrival_major)
from fct_observations where month_key between 202501 and 202512 group by 1,2,3;

select month_key%100,relation_key,extract(isodow from service_date)::int,arrival_planned_hour,
count(*),count(*) filter(where arrival_major)
from fct_observations where month_key between 202501 and 202512 and arrival_eligible
group by 1,2,3,4;
