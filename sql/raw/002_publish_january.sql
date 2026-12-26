-- Single atomic statement. No bootstrap, replacement or implicit approvals.
DO $publication$
BEGIN
    IF current_database() <> 'railway_bi' OR current_user <> 'railway_admin' THEN
        RAISE EXCEPTION 'Main owner connection required';
    END IF;
    LOCK TABLE raw.batch, raw.batch_file, raw.ingestion_run, raw.historical_calls,
        raw.national_monthly, raw.operational_points IN SHARE MODE NOWAIT;
    LOCK TABLE raw.current_batch IN ACCESS EXCLUSIVE MODE NOWAIT;
    IF EXISTS (SELECT FROM raw.current_batch)
       OR EXISTS (SELECT FROM raw.ingestion_run WHERE status='running')
       OR (SELECT count(*) FROM raw.batch) <> 3 THEN
        RAISE EXCEPTION 'Unexpected initial inventory';
    END IF;

    CREATE TEMP TABLE approved (
        source text PRIMARY KEY, period text, id uuid, fingerprint text,
        manifest_hash text, n bigint, parts integer
    ) ON COMMIT DROP;
    INSERT INTO pg_temp.approved VALUES
    ('historical','2025-01','fe92e716-01c7-4921-93b0-2ffbd3952f7d',
     '00ac8d75ba9e24d3738748a4af5a92c5df7126d46d444c4a79844f6e1e7bd192',
     '6870963ab2bcd85f76847ce648a186c2209d1b24917bfb899da652183f331139',1965004,1),
    ('national','2025-01','be7be41e-5904-4705-af08-1f9f85a701e7',
     '39758bcb36259b56ae6824d237bd35721853d75c20a1c0c054d915e633d57229',
     'e986e68934a81e7ced2c702f321487f552a7231cff5597df70fc7c9739d36c6e',1,1),
    ('points','2026-12-26','1612053e-27f8-4aba-8331-be7d8001dd8c',
     '912416925c3e69b8983ca8f83654dc0588035543a09f066ffc16472480e125c9',
     'fb433dd5c70cd1783832f09f0c60dceeb8185a9c4567b70541dd8e1d2b82d113',1359,14);

    IF (SELECT count(*) FROM pg_temp.approved a JOIN raw.batch b
          ON (a.source,a.period,a.id,a.fingerprint,a.n) =
             (b.source,b.period,b.batch_id,b.fingerprint,b.row_count)
        WHERE b.scope='full' AND b.contract_version=1
          AND EXISTS (SELECT FROM raw.ingestion_run r WHERE r.batch_id=b.batch_id
              AND r.status='loaded' AND r.inserted_rows=a.n
              AND r.manifest_sha256=a.manifest_hash AND r.validation->>'status'='checked')
          AND EXISTS (SELECT FROM raw.batch_file f WHERE f.batch_id=b.batch_id
              HAVING count(*)=a.parts AND sum(row_count)=a.n
              AND encode(sha256(convert_to(string_agg(part::text || ':' || sha256 || chr(10),
                  '' ORDER BY part),'UTF8')),'hex')=a.fingerprint)) <> 3 THEN
        RAISE EXCEPTION 'Approval evidence mismatch';
    END IF;

    -- Keep the full-scope constraint and composite foreign key in force.
    ALTER TABLE raw.current_batch ADD CONSTRAINT approved_m3_versions
        CHECK (batch_id IN ('fe92e716-01c7-4921-93b0-2ffbd3952f7d',
                            'be7be41e-5904-4705-af08-1f9f85a701e7',
                            '1612053e-27f8-4aba-8331-be7d8001dd8c'));
    REVOKE INSERT, UPDATE(batch_id) ON raw.current_batch FROM railway_ingest;
    ALTER TABLE raw.current_batch DROP CONSTRAINT historical_hold;
    INSERT INTO raw.current_batch(source,period,batch_id)
        SELECT source,period,id FROM pg_temp.approved;

    IF (SELECT count(*) FROM raw.active_historical_calls) <> 1965004
       OR (SELECT count(*) FROM raw.active_national_monthly) <> 1
       OR (SELECT count(*) FROM raw.active_operational_points) <> 1359 THEN
        RAISE EXCEPTION 'Active view count mismatch';
    END IF;
END
$publication$;
