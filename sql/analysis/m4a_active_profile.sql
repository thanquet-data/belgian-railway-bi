-- PostgreSQL. Run the entire file in a fresh session on railway_bi.
BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;
SELECT payload FROM raw.active_national_monthly;
-- Point inventory, snapshot classes and observed coverage
SELECT count(*),count(DISTINCT payload->>'ptcarid'),count(DISTINCT payload->>'longnamedutch') FROM raw.active_operational_points;
WITH h AS (SELECT ptcar_no,count(*) n FROM raw.active_historical_calls GROUP BY 1)
SELECT p.payload->>'classification',p.payload->>'class_en',count(*),count(n),sum(n)
FROM raw.active_operational_points p LEFT JOIN h ON h.ptcar_no=p.payload->>'ptcarid'
GROUP BY 1,2 ORDER BY 3 DESC;
SELECT train_serv,count(*),count(DISTINCT train_no),count(DISTINCT relation),count(DISTINCT relation_direction),
count(*) FILTER(WHERE relation_direction=''),count(*) FILTER(WHERE relation='') FROM raw.active_historical_calls GROUP BY 1;
-- Candidate circulation groups and ordering ambiguity
WITH g AS (
 SELECT datdep,train_no,count(*) n,count(DISTINCT train_serv) operators,
 count(DISTINCT relation) rel,count(DISTINCT nullif(relation_direction,'')) dirs,
 count(DISTINCT ptcar_no) pts,count(DISTINCT coalesce(nullif(planned_date_arr,'')||planned_time_arr,nullif(planned_date_dep,'')||planned_time_dep)) times
 FROM raw.active_historical_calls GROUP BY 1,2)
SELECT count(*),count(*) FILTER(WHERE operators>1),count(*) FILTER(WHERE rel>1),
count(*) FILTER(WHERE dirs>1),count(*) FILTER(WHERE pts<n),count(*) FILTER(WHERE n=1),
count(*) FILTER(WHERE times<n),max(n) FROM g;
WITH r AS (SELECT relation,count(DISTINCT nullif(relation_direction,'')) n FROM raw.active_historical_calls GROUP BY 1)
SELECT n,count(*) FROM r GROUP BY 1 ORDER BY 1;
SELECT thop1_cod,circ_typ,count(*),count(*) FILTER(WHERE planned_time_arr=''),count(*) FILTER(WHERE planned_time_dep=''),
count(*) FILTER(WHERE planned_time_arr=planned_time_dep AND planned_time_arr<>''),count(*) FILTER(WHERE relation_direction='')
FROM raw.active_historical_calls GROUP BY 1,2 ORDER BY 3 DESC;
SELECT count(*),count(DISTINCT batch_id),count(DISTINCT part),min(row_no),max(row_no),count(DISTINCT row_no),
count(*) FILTER(WHERE planned_time_arr='' AND planned_time_dep=''),
count(*) FILTER(WHERE real_date_arr<>'' AND datdep<>real_date_arr),
count(*) FILTER(WHERE real_date_dep<>'' AND datdep<>real_date_dep),
count(*) FILTER(WHERE real_date_arr='01FEB2025' OR real_date_dep='01FEB2025'),
count(*) FILTER(WHERE (real_time_arr='')<>(planned_time_arr='')),
count(*) FILTER(WHERE (real_time_dep='')<>(planned_time_dep=''))
FROM raw.active_historical_calls;
-- Revisited points and identical business payloads
WITH k AS (SELECT datdep,train_serv,train_no,ptcar_no,count(*) n,
 count(DISTINCT (planned_date_arr,planned_time_arr,planned_date_dep,planned_time_dep)) variants
 FROM raw.active_historical_calls GROUP BY 1,2,3,4)
 SELECT count(*),count(*) FILTER(WHERE n>1),sum(n-1),sum(n-variants),max(n) FROM k;
WITH d AS (SELECT datdep,train_no,relation,train_serv,ptcar_no,thop1_cod,line_no_dep,real_time_arr,real_time_dep,
planned_time_arr,planned_time_dep,delay_arr,delay_dep,circ_typ,relation_direction,ptcar_lg_nm_nl,line_no_arr,
planned_date_arr,planned_date_dep,real_date_arr,real_date_dep,count(*) n
FROM raw.active_historical_calls GROUP BY 1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21 HAVING count(*)>1)
SELECT count(*),coalesce(sum(n-1),0) FROM d;

-- Reuse across dates, directions, temporal order and timestamp comparisons
WITH g AS (SELECT train_no,count(DISTINCT train_serv) operators,count(DISTINCT relation) rel,count(DISTINCT nullif(relation_direction,'')) dirs,count(DISTINCT datdep) days FROM raw.active_historical_calls GROUP BY train_no)
SELECT count(*), count(*) FILTER(WHERE operators>1), count(*) FILTER(WHERE rel>1),count(*) FILTER(WHERE dirs>1),count(*) FILTER(WHERE days>1) FROM g;
WITH r AS (SELECT relation_direction,count(DISTINCT relation) rel FROM raw.active_historical_calls WHERE relation_direction<>'' GROUP BY 1)
SELECT count(*),count(*) FILTER(WHERE rel>1) FROM r;
WITH h AS (SELECT *,coalesce(to_date(nullif(planned_date_arr,''),'DDMONYYYY')+nullif(planned_time_arr,'')::time,to_date(nullif(planned_date_dep,''),'DDMONYYYY')+nullif(planned_time_dep,'')::time) t FROM raw.active_historical_calls),
seq AS (SELECT datdep,train_no,t,lag(t) OVER(PARTITION BY datdep,train_no ORDER BY row_no) prev FROM h)
SELECT count(*) FILTER(WHERE t<prev),count(*) FILTER(WHERE t=prev),count(*) FILTER(WHERE t IS NULL) FROM seq;
WITH h AS (SELECT nullif(delay_arr,'')::int a, nullif(delay_dep,'')::int d, real_time_arr,real_time_dep,
extract(epoch FROM ((to_date(nullif(real_date_arr,''),'DDMONYYYY')+nullif(real_time_arr,'')::time)-(to_date(nullif(planned_date_arr,''),'DDMONYYYY')+nullif(planned_time_arr,'')::time))) ca,
extract(epoch FROM ((to_date(nullif(real_date_dep,''),'DDMONYYYY')+nullif(real_time_dep,'')::time)-(to_date(nullif(planned_date_dep,''),'DDMONYYYY')+nullif(planned_time_dep,'')::time))) cd FROM raw.active_historical_calls)
SELECT count(a),count(d),count(*) FILTER(WHERE a<360),count(*) FILTER(WHERE a>=900),count(*) FILTER(WHERE a>0),
count(*) FILTER(WHERE a-ca<>0),count(*) FILTER(WHERE d-cd<>0),count(*) FILTER(WHERE a-ca=1),count(*) FILTER(WHERE d-cd=1),
count(*) FILTER(WHERE a-ca=50),count(*) FILTER(WHERE d-cd=50),count(*) FILTER(WHERE a IS NOT NULL AND ca IS NULL),
count(*) FILTER(WHERE d IS NOT NULL AND cd IS NULL),count(*) FILTER(WHERE a IS NULL AND ca IS NOT NULL),count(*) FILTER(WHERE d IS NULL AND cd IS NOT NULL),
count(*) FILTER(WHERE real_time_dep<>'' AND real_time_arr=''),count(*) FILTER(WHERE real_time_dep='' AND real_time_arr<>'') FROM h;
SELECT count(*),count(p.payload),count(*) FILTER(WHERE p.payload->>'longnamedutch'=h.ptcar_lg_nm_nl)
FROM raw.active_historical_calls h LEFT JOIN raw.active_operational_points p ON h.ptcar_no=p.payload->>'ptcarid';
SELECT datdep,train_serv,train_no,ptcar_no,array_agg(planned_time_arr ORDER BY row_no) FROM raw.active_historical_calls GROUP BY 1,2,3,4 HAVING count(*)>1;
SELECT count(DISTINCT (relation,relation_direction)),count(DISTINCT (train_serv,relation,relation_direction)),count(*) FILTER(WHERE train_no='' OR datdep='' OR train_serv='' OR ptcar_no='') FROM raw.active_historical_calls;

-- Edge cases, proposed arrival cohort and scope checks
WITH h AS (SELECT datdep,train_no,real_time_arr,real_time_dep,
 min(row_no) OVER w first_row,max(row_no) OVER w last_row,row_no
 FROM raw.active_historical_calls WINDOW w AS (PARTITION BY datdep,train_no))
SELECT count(*) FILTER(WHERE real_time_arr='' AND row_no=first_row),
count(*) FILTER(WHERE real_time_dep='' AND row_no=last_row),
count(*) FILTER(WHERE real_time_arr='' AND row_no<>first_row),
count(*) FILTER(WHERE real_time_dep='' AND row_no<>last_row) FROM h;
SELECT count(*) FILTER(WHERE a<360),count(*) FILTER(WHERE a>=900),count(*) FILTER(WHERE a>0),
count(*) FILTER(WHERE a IS NOT NULL),count(*) FILTER(WHERE a=359),count(*) FILTER(WHERE a=360),sum(a) FILTER(WHERE a>0)
FROM (SELECT nullif(delay_arr,'')::int a FROM raw.active_historical_calls
 WHERE real_date_arr<>'' AND planned_date_arr<>'' AND real_time_arr<>'' AND planned_time_arr<>'') h;
SELECT train_no,array_agg(DISTINCT train_serv) FROM raw.active_historical_calls GROUP BY train_no HAVING count(DISTINCT train_serv)>1;
SELECT count(*) FILTER(WHERE planned_date_arr<>'' AND datdep<>planned_date_arr),
count(*) FILTER(WHERE planned_date_dep<>'' AND datdep<>planned_date_dep),
count(*) FILTER(WHERE real_date_arr='01FEB2025'),count(*) FILTER(WHERE real_date_dep='01FEB2025'),
count(*) FILTER(WHERE real_date_arr<>'' AND planned_date_arr<>'' AND real_date_arr<>planned_date_arr)
FROM raw.active_historical_calls;
SELECT count(*),count(DISTINCT (batch_id,part,row_no)) FROM raw.active_operational_points;
SELECT count(*),count(DISTINCT (batch_id,part,row_no)),count(DISTINCT payload->>'maand') FROM raw.active_national_monthly;
COMMIT;
