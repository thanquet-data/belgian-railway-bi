select left(month_key::text,4)||'-'||right(month_key::text,2) as period,count(*),count(distinct service_date),
       count(*) filter(where arrival_eligible),count(*) filter(where arrival_under_six_minutes),
       count(*) filter(where arrival_major),count(*) filter(where departure_eligible),
       count(*) filter(where departure_under_six_minutes),count(*) filter(where departure_major),
       count(*) filter(where arrival_eligible and delay_arr>0),
       sum(delay_arr) filter(where arrival_eligible and delay_arr>0),
       count(*) filter(where real_date_arr<>service_date or real_date_dep<>service_date),
       count(*) filter(where train_no='' or ptcar_no=''),
       count(*) filter(where not point_matched),count(*) filter(where delay_arr is null),
       count(*) filter(where delay_dep is null),count(*) filter(where delay_arr<0),
       count(*) filter(where delay_dep<0),count(*) filter(where not arrival_agrees),
       count(*) filter(where not departure_agrees),
       count(*) filter(where (delay_arr is not null and not arrival_measurable)
                          or (delay_dep is not null and not departure_measurable)),
       count(*) filter(where real_date_arr>=date '2026-01-01' or real_date_dep>=date '2026-01-01'),
       count(*) filter(where delay_arr is not null and (actual_arrival_at is null or planned_arrival_at is null)),
       count(*) filter(where delay_dep is not null and (actual_departure_at is null or planned_departure_at is null)),
       count(*) filter(where planned_date_arr>=date '2026-01-01' or planned_date_dep>=date '2026-01-01')
from analytics_marts.fct_observations
group by 1 order by 1;
