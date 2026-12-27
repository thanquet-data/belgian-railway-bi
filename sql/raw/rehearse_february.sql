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
