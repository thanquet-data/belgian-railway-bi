-- Execute inside the same transaction as the reviewed pg_temp.release_request.
-- Required fields: source, period, id (uuid), previous_id (nullable uuid),
-- fingerprint, manifest_hash, n (bigint). Always supply both monthly sources.
DO $publish$
DECLARE
    month_id text;
BEGIN
    IF current_user <> 'railway_admin' OR current_database() NOT IN
        ('railway_bi','railway_ingestion_test') THEN RAISE EXCEPTION 'Wrong target'; END IF;
    LOCK TABLE raw.batch,raw.batch_file,raw.ingestion_run,raw.historical_calls,
        raw.national_monthly,raw.operational_points IN SHARE MODE NOWAIT;
    LOCK TABLE raw.current_batch IN ACCESS EXCLUSIVE MODE NOWAIT;
    SELECT min(period) INTO month_id FROM pg_temp.release_request;
    IF month_id IS NULL OR month_id !~ '^[0-9]{4}-(0[1-9]|1[0-2])$'
       OR (SELECT count(*) FROM pg_temp.release_request)<>2
       OR EXISTS (SELECT FROM raw.ingestion_run WHERE status='running')
       OR (SELECT count(*) FROM raw.current_batch WHERE source='points')<>1
       OR NOT EXISTS (SELECT FROM raw.current_batch WHERE source='points'
           AND batch_id='1612053e-27f8-4aba-8331-be7d8001dd8c' AND period='2026-12-26')
    THEN RAISE EXCEPTION 'Unexpected release scope'; END IF;

    IF (SELECT count(DISTINCT b.source) FROM pg_temp.release_request a
        JOIN raw.batch b ON (b.source,b.period,b.batch_id,b.fingerprint,b.row_count)
            =(a.source,a.period,a.id,a.fingerprint,a.n)
        LEFT JOIN raw.current_batch c ON c.source=b.source AND c.period=b.period
        WHERE b.period=month_id AND b.scope='full' AND b.contract_version=1
          AND c.batch_id IS NOT DISTINCT FROM a.previous_id
          AND EXISTS (SELECT FROM raw.ingestion_run r JOIN raw.batch_file f USING(batch_id)
             WHERE r.batch_id=b.batch_id AND r.source=b.source AND r.period=b.period
               AND f.part=1 AND f.row_count=b.row_count AND r.status='loaded'
               AND r.inserted_rows=a.n AND r.manifest_sha256=a.manifest_hash
               AND r.validation->>'manifest_sha256'=a.manifest_hash
               AND r.validation->>'sha256'=f.sha256
               AND r.validation->>'requested_period'=month_id
               AND r.validation->>'source'=b.source AND r.validation->>'scope'='full'
               AND r.validation->>'status'='checked' AND r.validation->>'complete_batch'='true'
               AND (r.validation->>'complete_records')::bigint=a.n
               AND (b.source='national' OR (r.validation->>'prefix_verified'='true'
                   AND r.validation->>'blocking'='false' AND r.validation->>'rejected'='0'))
               AND encode(sha256(convert_to('1:'||f.sha256||chr(10),'UTF8')),'hex')=a.fingerprint)
          AND (SELECT count(*) FROM raw.batch_file WHERE batch_id=a.id)=1
          AND ((b.source='national' AND a.n=1 AND
                (SELECT count(*) FROM raw.national_monthly WHERE batch_id=a.id)=1 AND
                EXISTS (SELECT FROM raw.national_monthly WHERE batch_id=a.id AND payload->>'maand'=month_id))
            OR (b.source='historical' AND EXISTS (
                SELECT FROM raw.historical_calls WHERE batch_id=a.id
                HAVING count(*)=a.n AND count(datdep)=a.n
                   AND bool_and(to_char(to_date(datdep,'DDMONYYYY'),'YYYY-MM')=month_id)
                   AND count(DISTINCT to_date(datdep,'DDMONYYYY'))=
                      ((month_id||'-01')::date + interval '1 month')::date-(month_id||'-01')::date)))
       )<>2 THEN RAISE EXCEPTION 'Release evidence mismatch'; END IF;

    INSERT INTO raw.approved_version(batch_id,fingerprint,manifest_hash,approved_rows,previous_id)
    SELECT id,fingerprint,manifest_hash,n,previous_id FROM pg_temp.release_request
    WHERE id IS DISTINCT FROM previous_id;
    INSERT INTO raw.current_batch(source,period,batch_id)
    SELECT source,period,id FROM pg_temp.release_request
    WHERE id IS DISTINCT FROM previous_id
    ON CONFLICT(source,period) DO UPDATE SET batch_id=excluded.batch_id;
END
$publish$;
