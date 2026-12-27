-- Bind the snapshot and historical version UUIDs, in that order, for any month.
WITH points AS (
    SELECT payload->>'ptcarid' AS id, payload->>'longnamedutch' AS dutch,
           payload->'geo_point_2d'->>'lat' AS lat, payload->'geo_point_2d'->>'lon' AS lon
    FROM raw.operational_points WHERE batch_id=%s
), events AS (
    SELECT h.*, p.*,
        nullif(delay_arr,'')::integer AS a, nullif(delay_dep,'')::integer AS d,
        extract(epoch FROM (
            (to_date(nullif(real_date_arr,''),'DDMONYYYY') + nullif(real_time_arr,'')::time)
          - (to_date(nullif(planned_date_arr,''),'DDMONYYYY') + nullif(planned_time_arr,'')::time)
        )) AS clock_a,
        extract(epoch FROM (
            (to_date(nullif(real_date_dep,''),'DDMONYYYY') + nullif(real_time_dep,'')::time)
          - (to_date(nullif(planned_date_dep,''),'DDMONYYYY') + nullif(planned_time_dep,'')::time)
        )) AS clock_d
    FROM raw.historical_calls h LEFT JOIN points p ON p.id=h.ptcar_no
    WHERE h.batch_id=%s
)
SELECT count(*) AS observations, count(DISTINCT train_no) AS train_numbers,
       count(DISTINCT ptcar_no) AS point_ids, count(DISTINCT id) AS matched_ids,
       count(id) AS matched_rows, count(*) FILTER (WHERE dutch=ptcar_lg_nm_nl) AS name_matches,
       count(*) FILTER (WHERE lat IS NOT NULL AND lon IS NOT NULL) AS located,
       count(*) FILTER (WHERE a=0) AS zero_arr, count(*) FILTER (WHERE d=0) AS zero_dep,
       count(*) FILTER (WHERE a<0) AS negative_delay_arr,
       count(*) FILTER (WHERE d<0) AS negative_delay_dep,
       count(*) FILTER (WHERE a<>clock_a) AS delay_arr_mismatch,
       count(*) FILTER (WHERE d<>clock_d) AS delay_dep_mismatch,
       count(*) FILTER (WHERE a-clock_a=50) AS delay_arr_plus_50s,
       count(*) FILTER (WHERE d-clock_d=50) AS delay_dep_plus_50s,
       count(*) FILTER (WHERE a IS NOT NULL AND clock_a IS NULL) AS arr_without_clock,
       count(*) FILTER (WHERE d IS NOT NULL AND clock_d IS NULL) AS dep_without_clock
FROM events;
