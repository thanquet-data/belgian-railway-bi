-- Only for scripts/rehearse_february.py on its offline clone and inside BEGIN.
DO $proof$
DECLARE
    dummy uuid := gen_random_uuid();
BEGIN
    IF inet_server_addr() IS NOT NULL OR current_setting('listen_addresses')<>'' THEN
        RAISE EXCEPTION 'Offline clone required';
    END IF;
    IF (SELECT count(*) FROM raw.approved_version)<>3 OR EXISTS (
        SELECT FROM original c JOIN raw.batch b USING(batch_id)
        LEFT JOIN raw.approved_version a USING(batch_id)
        WHERE (a.fingerprint,a.approved_rows) IS DISTINCT FROM (b.fingerprint,b.row_count)
    ) OR EXISTS (TABLE original EXCEPT TABLE raw.current_batch)
      OR has_table_privilege('railway_ingest','raw.current_batch','INSERT')
      OR has_column_privilege('railway_ingest','raw.current_batch','batch_id','UPDATE')
    THEN RAISE EXCEPTION 'Approvals or grants changed'; END IF;
    -- Even an owner-created approval row must not defeat the existing full-only FK.
    BEGIN
        INSERT INTO raw.batch(batch_id,source,period,scope,fingerprint,contract_version,row_count)
        VALUES (dummy,'historical','2025-02','partial',repeat('a',64),1,1);
        INSERT INTO raw.approved_version(batch_id,fingerprint,manifest_hash,approved_rows)
        VALUES (dummy,repeat('a',64),repeat('b',64),1);
        INSERT INTO raw.current_batch(source,period,batch_id) VALUES ('historical','2025-02',dummy);
        RAISE EXCEPTION 'Partial batch accepted';
    EXCEPTION WHEN foreign_key_violation THEN
        RAISE NOTICE 'Partial batch blocked';
    END;
    BEGIN
        INSERT INTO raw.current_batch(source,period,batch_id)
        SELECT source,period,batch_id FROM raw.batch WHERE source='national' AND period='2025-02';
        RAISE EXCEPTION 'Unapproved full batch accepted';
    EXCEPTION WHEN foreign_key_violation THEN
        RAISE NOTICE 'Unapproved batch blocked';
    END;
END
$proof$;

CREATE TEMP TABLE release_request (
    source text PRIMARY KEY, period text NOT NULL, id uuid NOT NULL,
    previous_id uuid, fingerprint text NOT NULL, manifest_hash text NOT NULL,
    n bigint NOT NULL CHECK (n>0)
) ON COMMIT DROP;
INSERT INTO pg_temp.release_request VALUES
('historical','2025-02','108836c8-fef8-4abb-9e40-407b9069da21',NULL,
'b267067e7ae6e617e809aa85e2714c5975d2d21663857052b6d70497d34c86d6',
'9e00b47c5c5a3b76d7ce3b34615e157e38399c4801f925845b4c2113b1981908',1522221),
('national','2025-02','86119f3d-0bee-4e29-bbd7-bcd8c3d80880',NULL,
'048343c3462225cac41e6c9477c2320ad57e7a339bb5d91be2f72005e9f6a326',
'25b4100ff0115daf29034f28a1fb0b6ed6a4122cc3e41cc00bab919e783d1b9e',1);
