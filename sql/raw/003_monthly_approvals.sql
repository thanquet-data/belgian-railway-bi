-- Owner migration, only inside an explicitly approved publication transaction.
-- Keep the existing UUID guard until the replacement FK is validated.
DO $bootstrap$
BEGIN
    IF current_database() <> 'railway_bi' OR current_user <> 'railway_admin' THEN
        RAISE EXCEPTION 'Main owner connection required';
    END IF;
    LOCK TABLE raw.current_batch IN ACCESS EXCLUSIVE MODE NOWAIT;
    IF (SELECT count(*) FROM raw.current_batch) <> 3 OR EXISTS (
        SELECT FROM raw.current_batch WHERE batch_id NOT IN
        ('fe92e716-01c7-4921-93b0-2ffbd3952f7d','be7be41e-5904-4705-af08-1f9f85a701e7',
         '1612053e-27f8-4aba-8331-be7d8001dd8c')
    ) THEN RAISE EXCEPTION 'Review initial active versions'; END IF;

    CREATE TABLE raw.approved_version (
        batch_id uuid PRIMARY KEY REFERENCES raw.batch,
        fingerprint text NOT NULL CHECK (fingerprint ~ '^[0-9a-f]{64}$'),
        manifest_hash text NOT NULL CHECK (manifest_hash ~ '^[0-9a-f]{64}$'),
        approved_rows bigint NOT NULL CHECK (approved_rows>0),
        previous_id uuid REFERENCES raw.batch,
        recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
        recorded_by name NOT NULL DEFAULT current_user
    );
    INSERT INTO raw.approved_version(batch_id,fingerprint,manifest_hash,approved_rows)
    SELECT b.batch_id,b.fingerprint,r.manifest_sha256,b.row_count
    FROM raw.current_batch c JOIN raw.batch b USING(batch_id)
    JOIN raw.ingestion_run r USING(batch_id)
    WHERE r.status='loaded' AND r.validation->>'status'='checked'
      AND r.inserted_rows=b.row_count AND b.scope='full'
      AND r.manifest_sha256=CASE b.source
        WHEN 'historical' THEN '6870963ab2bcd85f76847ce648a186c2209d1b24917bfb899da652183f331139'
        WHEN 'national' THEN 'e986e68934a81e7ced2c702f321487f552a7231cff5597df70fc7c9739d36c6e'
        WHEN 'points' THEN 'fb433dd5c70cd1783832f09f0c60dceeb8185a9c4567b70541dd8e1d2b82d113' END;
    ALTER TABLE raw.current_batch ADD CONSTRAINT approved_version_fk
        FOREIGN KEY(batch_id) REFERENCES raw.approved_version;
    ALTER TABLE raw.current_batch DROP CONSTRAINT approved_m3_versions;
END
$bootstrap$;
