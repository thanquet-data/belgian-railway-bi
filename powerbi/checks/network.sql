-- M5 baseline only, including nested cohorts.
BEGIN READ ONLY;
SET LOCAL search_path = analytics_marts;
select count(*),count(distinct point_key),count(distinct ptcarid),count(distinct (latitude,longitude)),count(*) filter(where latitude not between 49.4 and 51.6 or longitude not between 2.4 and 6.5),count(*) filter(where latitude is null or longitude is null) from dim_point;
select month_key,count(distinct point_key),count(*),count(*) filter(where arrival_eligible),count(*) filter(where arrival_eligible and delay_arr>=900) from (select * from fct_observations where month_key in (202501,202502)) group by 1;
select count(*) from (select * from fct_observations where month_key in (202501,202502)) o left join dim_point p using(point_key) where p.ptcarid is null;
WITH a AS (
    SELECT point_key, count(*) calls, count(*) FILTER (WHERE arrival_eligible) n,
           count(*) FILTER (WHERE arrival_eligible AND delay_arr >= 900) bad
    FROM (select * from fct_observations where month_key in (202501,202502)) GROUP BY point_key
), b AS (
    SELECT *, bad::numeric / nullif(n, 0) rate FROM dim_point LEFT JOIN a USING (point_key)
)
select calls is not null,count(*),count(distinct point_key),count(distinct ptcarid),count(distinct longnamefrench),count(distinct (latitude,longitude)),count(*) filter(where latitude is null or longitude is null),min(latitude),max(latitude),min(longitude),max(longitude),sum(calls),sum(n),sum(bad),min(snapshot_date) from b group by 1;

WITH a AS (
    SELECT point_key, count(*) calls, count(*) FILTER (WHERE arrival_eligible) n,
           count(*) FILTER (WHERE arrival_eligible AND delay_arr >= 900) bad
    FROM (select * from fct_observations where month_key in (202501,202502)) GROUP BY point_key
), b AS (
    SELECT *, bad::numeric / nullif(n, 0) rate FROM dim_point LEFT JOIN a USING (point_key)
)
select class_en,count(*),sum(calls) from b where calls>0 group by 1;

WITH a AS (
    SELECT point_key, count(*) calls, count(*) FILTER (WHERE arrival_eligible) n,
           count(*) FILTER (WHERE arrival_eligible AND delay_arr >= 900) bad
    FROM (select * from fct_observations where month_key in (202501,202502)) GROUP BY point_key
), b AS (
    SELECT *, bad::numeric / nullif(n, 0) rate FROM dim_point LEFT JOIN a USING (point_key)
)
select count(*) filter(where n=0),percentile_disc(array[0.1,0.25,0.5,0.75,0.9]) within group(order by n),count(*) filter(where n>=500),count(*) filter(where n>=1000),count(*) filter(where n>=2000),sum(n) filter(where n>=1000) from b where calls>0;

WITH a AS (
    SELECT point_key, count(*) calls, count(*) FILTER (WHERE arrival_eligible) n,
           count(*) FILTER (WHERE arrival_eligible AND delay_arr >= 900) bad
    FROM (select * from fct_observations where month_key in (202501,202502)) GROUP BY point_key
), b AS (
    SELECT *, bad::numeric / nullif(n, 0) rate FROM dim_point LEFT JOIN a USING (point_key)
)
select ptcarid,longnamefrench,n,bad,round(100*rate,3) from b where n>=1000 order by b.rate desc,n desc,longnamefrench,ptcarid limit 10;

WITH a AS (
    SELECT point_key, count(*) calls, count(*) FILTER (WHERE arrival_eligible) n,
           count(*) FILTER (WHERE arrival_eligible AND delay_arr >= 900) bad
    FROM (select * from fct_observations where month_key in (202501,202502)) GROUP BY point_key
), b AS (
    SELECT *, bad::numeric / nullif(n, 0) rate FROM dim_point LEFT JOIN a USING (point_key)
)
select ptcarid,longnamefrench,n,bad,round(100*rate,3) from b where n>=10000 order by rate desc limit 5;

WITH a AS (
    SELECT point_key, count(*) calls, count(*) FILTER (WHERE arrival_eligible) n,
           count(*) FILTER (WHERE arrival_eligible AND delay_arr >= 900) bad
    FROM (select * from fct_observations where month_key in (202501,202502)) GROUP BY point_key
), b AS (
    SELECT *, bad::numeric / nullif(n, 0) rate FROM dim_point LEFT JOIN a USING (point_key)
)
select latitude,longitude,string_agg(ptcarid,',') from b where calls>0 group by 1,2 having count(*)>1 limit 10;

WITH a AS (
    SELECT point_key, count(*) calls, count(*) FILTER (WHERE arrival_eligible) n,
           count(*) FILTER (WHERE arrival_eligible AND delay_arr >= 900) bad
    FROM (select * from fct_observations where month_key in (202501,202502)) GROUP BY point_key
), b AS (
    SELECT *, bad::numeric / nullif(n, 0) rate FROM dim_point LEFT JOIN a USING (point_key)
)
select ptcarid,longnamefrench,calls,n from b where n=0;

WITH a AS (
    SELECT point_key, count(*) calls, count(*) FILTER (WHERE arrival_eligible) n,
           count(*) FILTER (WHERE arrival_eligible AND delay_arr >= 900) bad
    FROM (select * from fct_observations where month_key in (202501,202502)) GROUP BY point_key
), b AS (
    SELECT *, bad::numeric / nullif(n, 0) rate FROM dim_point LEFT JOIN a USING (point_key)
)
select count(*),sum(n),sum(bad) from b where n>=10000 and rate>=0.04;
-- Local scatter acceptance and the upper-right subset.
WITH points AS (
    SELECT point_key, count(*) AS n, count(*) FILTER (WHERE delay_arr >= 900) AS major
    FROM (select * from fct_observations where month_key in (202501,202502)) WHERE arrival_eligible GROUP BY point_key
)
SELECT count(*) AS geographic_points, count(*) FILTER (WHERE n >= 1000) AS qualifying,
       count(*) FILTER (WHERE n >= 10000 AND major >= 0.04 * n) AS priority,
       max(major::numeric / n) FILTER (WHERE n >= 1000) AS peak
FROM points;

SELECT ptcarid, longnamefrench, count(*) AS eligible,
       count(*) FILTER (WHERE delay_arr >= 900) AS major
FROM (select * from fct_observations where month_key in (202501,202502)) JOIN dim_point USING (point_key)
WHERE arrival_eligible
GROUP BY ptcarid, longnamefrench
HAVING count(*) >= 10000 AND count(*) FILTER (WHERE delay_arr >= 900) >= 0.04 * count(*)
ORDER BY major DESC, ptcarid;
ROLLBACK;
