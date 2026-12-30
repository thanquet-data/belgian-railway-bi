-- Mission 038. Run as railway_bi_reader. All ratios use pooled eligible counts.
BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;
SET LOCAL search_path = pg_catalog, analytics_marts;

-- Service month, half-year and year. National measures stay at monthly grain.
with monthly as (
 select month_key, count(*) calls, count(*) filter(where arrival_eligible) a,
 count(*) filter(where arrival_under_six_minutes) ok,
 count(*) filter(where arrival_major) bad,
 count(*) filter(where departure_eligible) d,
 count(*) filter(where departure_under_six_minutes) dok,
 count(*) filter(where not arrival_agrees) am,
 count(*) filter(where not departure_agrees) dm,
 count(*) filter(where departure_gap_seconds=50) plus50,
 count(*) filter(where departure_gap_seconds=-50) minus50
 from fct_observations where month_key between 202501 and 202512 group by 1
), paired as (
 select m.*, case when month_key<=202506 then 1 else 2 end half_year, n.reg,n.tel
 from monthly m join fct_national_monthly n using(month_key)
)
select half_year,month_key,sum(calls),sum(a),sum(ok),sum(bad),
 round(100.0*sum(ok)/sum(a),2) arrival_pct, round(100.0*sum(bad)/sum(a),2) major_pct,
 round(100.0*sum(reg)/sum(tel),2) national_pct,
 sum(d),round(100.0*sum(dok)/sum(d),2) departure_pct,
 sum(am),round(100.0*sum(am)/sum(a),2) arr_disagreement,
 sum(dm),round(100.0*sum(dm)/sum(d),2) dep_disagreement,sum(plus50),sum(minus50)
from paired group by rollup(half_year,month_key) order by 1,2;

-- All eligible days, with volume and incidence ranked separately.
with days as (
 select service_date,count(*) n,count(*) filter(where arrival_major) bad,
 count(*) filter(where arrival_under_six_minutes) ok
 from fct_observations where month_key between 202501 and 202512 and arrival_eligible group by 1
), ranked as (
 select *,row_number() over(order by bad::numeric/n desc,service_date) severity,
 row_number() over(order by bad desc,service_date) burden from days
)
select *,round(100.0*bad/n,2),round(100.0*ok/n,2) from ranked
where severity<=5 or burden<=5 order by severity;

-- Compare geographic screens. The first is the current Power BI rule.
with points as (
 select point_key,count(*) n,count(*) filter(where arrival_major) bad
 from fct_observations where month_key between 202501 and 202512 and arrival_eligible group by 1
)
select floor_n,count(*) assessed,count(*) filter(where 100*bad>=4*n) priority,
 sum(n) filter(where 100*bad>=4*n) eligible,sum(bad) filter(where 100*bad>=4*n) major
from points cross join (values(10000),(25000),(50000),(60000),(100000)) thresholds(floor_n)
where n>=floor_n group by 1 order by 1;

-- Volume and rate by point and by relation label (both directions pooled).
-- Retain missing relation labels in the denominator audit only.
with groups as (
 select point_key,r.relation,grouping(point_key) kind,count(*) n,
 count(*) filter(where arrival_major) bad
 from fct_observations o join dim_relation r using(relation_key)
 where month_key between 202501 and 202512 and arrival_eligible
 group by grouping sets ((point_key),(r.relation))
), labeled as (
 select kind,coalesce(ptcarid,relation) id,longnamefrench,n,bad
 from groups left join dim_point using(point_key)
), ranks as (
 select *,row_number() over(partition by kind order by bad desc,id) burden,
 row_number() over(partition by kind order by bad::numeric/n desc,n desc,id) severity
 from labeled where n>=10000 and nullif(trim(id),'') is not null
)
select *,round(100.0*bad/n,2) pct from ranks
where burden<=5 or severity<=5 or (kind=0 and n>=50000 and 100*bad>=4*n)
union all select kind,id,longnamefrench,n,bad,null,null,null from labeled where nullif(trim(id),'') is null
order by 1,6;

-- Same service weekday and scheduled hour convention as the operational matrix.
with slots as (
 select extract(isodow from service_date) dow,arrival_planned_hour hr,count(*) n,
 count(*) filter(where arrival_major) bad,
 count(*) filter(where planned_date_arr<>service_date) overnight
 from fct_observations where month_key between 202501 and 202512 and arrival_eligible
 group by grouping sets ((1,2),(1),(2))
), ranked as (
 select *,row_number() over(partition by dow is null,hr is null order by bad::numeric/n desc,dow,hr) severity,
 row_number() over(partition by dow is null,hr is null order by bad desc,dow,hr) burden
 from slots where n>=10000
)
select *,round(100.0*bad/n,2) pct from ranked where severity<=7 or burden<=5 order by dow is null,hr is null,severity;
-- Sensitivity checks. A threshold crossing can change a classification.
with events as (
 select case when month_key <= 202505 then 'Jan-May' when month_key=202506 then 'June' else 'Jul-Dec' end period,
 departure_gap_seconds gap, delay_dep reported, departure_recalculated_seconds computed
 from fct_observations where month_key between 202501 and 202512 and departure_eligible
)
select period,count(*) n,count(*) filter(where gap<>0) mismatches,
 count(*) filter(where abs(gap)<=60 and gap<>0) within_minute,
 count(*) filter(where (reported<360)<>(computed<360)) cross_six,
 count(*) filter(where (reported>=900)<>(computed>=900)) cross_major,
 count(*) filter(where reported<360)-count(*) filter(where computed<360) net_under_six
from events group by 1 order by 1;

-- Month-by-month stability, timing and overlap of two investigation cohorts.
select month_key,count(*) filter(where relation='EURST') eurst,
 count(*) filter(where relation='EURST' and arrival_major) eurst_major,
 count(*) filter(where arrival_planned_hour=18 and extract(isodow from service_date) in (4,5)) slot_n,
 count(*) filter(where arrival_planned_hour=18 and extract(isodow from service_date) in (4,5) and arrival_major) slot_major,
 count(*) filter(where ptcar_no='504' and arrival_major) halle_major,
 count(*) filter(where ptcar_no='504' and arrival_major and relation='EURST') halle_eurst,
 count(*) filter(where nullif(trim(relation),'') is null) unlabelled
from fct_observations join dim_relation using(relation_key)
where month_key between 202501 and 202512 and arrival_eligible
group by rollup(month_key) order by 1;
ROLLBACK;
