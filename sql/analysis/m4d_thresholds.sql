-- Compare like-for-like events in the enriched view against the staging matrix.
begin transaction isolation level repeatable read read only;
with paired as materialized (
    select side, published, recalculated, published_band, recalculated_band
    from analytics_intermediate.int_call_context
    cross join lateral (values
        ('arrival', arrival_eligible, delay_arr, arrival_recalculated_seconds,
         arrival_reported_band, arrival_recalculated_band),
        ('departure', departure_eligible, delay_dep, departure_recalculated_seconds,
         departure_reported_band, departure_recalculated_band)
    ) ev(side, eligible, published, recalculated, published_band, recalculated_band)
    where eligible and service_date between date '2025-01-01' and date '2025-01-31'
), counts as (
    select side, cutoff, count(*) as denominator,
           count(*) filter (where published_band <> recalculated_band) as band_changes,
           count(*) filter (where published < cutoff and recalculated >= cutoff) as crossed_up,
           count(*) filter (where published >= cutoff and recalculated < cutoff) as crossed_down,
           count(*) filter (where case when cutoff=360 then published<360
                                        else published>=900 end) as reported_n,
           count(*) filter (where case when cutoff=360 then recalculated<360
                                        else recalculated>=900 end) as recalculated_n
    from paired cross join (values (360),(900)) thresholds(cutoff)
    group by side,cutoff
)
select counts.*,
       round(100.0*reported_n/denominator,6) as reported_pct,
       round(100.0*recalculated_n/denominator,6) as recalculated_pct,
       round(100.0*(recalculated_n-reported_n)/denominator,6) as difference_pp
from counts order by side,cutoff;
commit;
