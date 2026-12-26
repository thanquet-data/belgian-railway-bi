-- Independent read-only pilot checks. This expects exactly one version per input.
WITH calls AS (
    SELECT h.*,
        nullif(delay_arr,'')::int - extract(epoch FROM
            ((to_date(real_date_arr,'DDMONYYYY') + real_time_arr::time) -
             (to_date(planned_date_arr,'DDMONYYYY') + planned_time_arr::time))) AS arr_gap,
        nullif(delay_dep,'')::int - extract(epoch FROM
            ((to_date(real_date_dep,'DDMONYYYY') + real_time_dep::time) -
             (to_date(planned_date_dep,'DDMONYYYY') + planned_time_dep::time))) AS dep_gap
    FROM (SELECT h.batch_id,h.datdep,h.ptcar_no,h.ptcar_lg_nm_nl,h.train_no,
                 h.delay_arr,h.delay_dep,h.thop1_cod,
                 nullif(real_date_arr,'') real_date_arr, nullif(real_time_arr,'') real_time_arr,
                 nullif(planned_date_arr,'') planned_date_arr, nullif(planned_time_arr,'') planned_time_arr,
                 nullif(real_date_dep,'') real_date_dep, nullif(real_time_dep,'') real_time_dep,
                 nullif(planned_date_dep,'') planned_date_dep, nullif(planned_time_dep,'') planned_time_dep
          FROM raw.historical_calls h) h
    JOIN raw.batch b USING(batch_id)
    WHERE b.period='2025-01' AND b.scope='partial'
), metrics AS (
    SELECT count(*) AS calls, count(DISTINCT ptcar_no) AS ids,
        count(DISTINCT train_no) AS trains, count(*) FILTER (WHERE datdep='01JAN2025') AS day_one,
        count(*) FILTER (WHERE thop1_cod='') AS empty_code,
        count(*) FILTER (WHERE delay_arr='') AS empty_arr,
        count(*) FILTER (WHERE delay_dep='') AS empty_dep,
        count(*) FILTER (WHERE delay_arr='0') AS zero_arr,
        count(*) FILTER (WHERE delay_dep='0') AS zero_dep,
        count(*) FILTER (WHERE nullif(delay_arr,'')::int<0) AS negative_arr,
        count(*) FILTER (WHERE nullif(delay_dep,'')::int<0) AS negative_dep,
        count(*) FILTER (WHERE arr_gap<>0) AS mismatch_arr,
        count(*) FILTER (WHERE dep_gap<>0) AS mismatch_dep,
        count(*) FILTER (WHERE arr_gap=50) AS plus50_arr,
        count(*) FILTER (WHERE dep_gap=50) AS plus50_dep,
        count(*) FILTER (WHERE EXISTS (
            SELECT FROM raw.active_operational_points p
            WHERE p.payload->>'ptcarid'=ptcar_no AND p.payload->>'longnamedutch'=ptcar_lg_nm_nl
        )) AS matched
    FROM calls
)
SELECT metrics.*,
    (SELECT count(*) FROM raw.active_historical_calls) AS active_calls,
    (SELECT count(*) FROM raw.active_operational_points) AS points,
    (SELECT count(DISTINCT payload->>'ptcarid') FROM raw.active_operational_points) AS unique_points,
    (SELECT count(*) FROM raw.active_national_monthly) AS national,
    (SELECT count(*) FROM raw.active_national_monthly WHERE payload->>'maand'='2025-01'
      AND payload->>'tel'='115021' AND payload->>'reg'='105054'
      AND round((payload->>'regelmaat')::numeric,2)=91.33) AS national_match,
    (SELECT count(*) FROM raw.batch_file) AS files,
    (SELECT count(*) FROM raw.batch) AS versions,
    (SELECT sum(pg_total_relation_size(oid)) FROM pg_class
     WHERE relnamespace='raw'::regnamespace AND relkind='r') AS raw_bytes
FROM metrics;
