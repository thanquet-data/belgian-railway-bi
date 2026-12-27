{{ config(tags=['baseline_2025_01']) }}
-- Expected results come from sql/analysis/m4d_sensitivity.sql, staging only.
with measured as materialized (
    select side, p, c, eligible, status
    from {{ ref('int_call_events') }}
    cross join lateral (values
        ('arr',delay_arr,arrival_recalculated_seconds,arrival_eligible,arrival_status),
        ('dep',delay_dep,departure_recalculated_seconds,departure_eligible,departure_status)
    ) e(side,p,c,eligible,status)
    where service_date between date '2025-01-01' and date '2025-01-31'
), actual as (
    select side, count(*) as observations, count(*) filter(where eligible) as paired,
        count(*) filter(where status='no_event_data') as absent,
        count(*) filter(where status='incomplete_timestamps') as incomplete,
        count(*) filter(where eligible and p<360) as pub_under,
        count(*) filter(where eligible and c<360) as calc_under,
        count(*) filter(where eligible and p>=900) as pub_major,
        count(*) filter(where eligible and c>=900) as calc_major,
        count(*) filter(where p<>c) as mismatches,
        count(*) filter(where p-c=1) as plus_one,
        count(*) filter(where p-c=50) as plus_fifty,
        count(*) filter(where p-c=51) as plus_fifty_one
    from measured group by side
), expected as (
    values ('arr',1965004,1869060,95940,4,1712336,1713676,42052,42021,414179,281182,103963,14077),
           ('dep',1965004,1869225,95773,6,1715756,1715790,41040,41041,145060,138059,17,0)
)
select * from expected except select * from actual
