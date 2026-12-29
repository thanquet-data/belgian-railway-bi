-- Run inside an owner transaction. No default, no backfill and no KPI change.
DO $$ BEGIN
    IF current_user <> 'railway_admin' OR current_database() NOT IN
        ('railway_bi','railway_ingestion_test') THEN RAISE EXCEPTION 'Wrong target'; END IF;
END $$;
ALTER TABLE raw.historical_calls ADD COLUMN op1_cod text;
COMMENT ON COLUMN raw.historical_calls.op1_cod IS
    'Verbatim OP1_COD. NULL when absent from the source schema. Empty CSV fields remain empty.';
CREATE OR REPLACE VIEW raw.active_historical_calls AS
SELECT t.* FROM raw.historical_calls t JOIN raw.current_batch c USING(batch_id)
WHERE c.source='historical';
