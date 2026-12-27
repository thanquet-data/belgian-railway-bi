begin transaction isolation level repeatable read read only;
with e as materialized (
    select delay_arr r, arrival_recalculated_seconds c, arrival_gap_seconds g,
           thop1_cod code, train_serv op, ptcar_no, service_date, train_no
    from analytics_intermediate.int_call_events
    where arrival_eligible and service_date between date '2025-01-01' and date '2025-01-31'
)
select case when g in (0,1,50,51) then g::text else 'other' end as gap,
       count(*), count(distinct service_date), count(distinct ptcar_no),
       count(distinct train_no), count(*) filter(where code='='),
       count(*) filter(where op='SNCB/NMBS'),
       count(*) filter(where r>=360 and c<360), count(*) filter(where r<360 and c>=360),
       count(*) filter(where r>=900 and c<900), count(*) filter(where r<900 and c>=900),
       count(*) filter(where r>0 and c<0), min(g), max(g)
from e group by 1 order by 1;
select count(*),count(distinct observation_key), count(*) filter(where not point_matched),
       count(distinct point_batch_id),min(point_snapshot_date),count(distinct ptcarid),
       count(*) filter(where is_jan13_alternative_service_day),
       count(*) filter(where arrival_planned_hour is null),
       count(*) filter(where departure_planned_hour is null)
from analytics_intermediate.int_call_context;
commit;
