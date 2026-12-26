-- One-time migration for an explicitly selected target. Run as the owner.
DO $$ BEGIN
    IF current_database() <> 'railway_ingestion_test' AND
       (current_database() <> 'railway_bi' OR
        current_setting('railway.deploy_target', true) IS DISTINCT FROM 'railway_bi') THEN
        RAISE EXCEPTION 'Wrong deployment database';
    END IF;
END $$;
CREATE SCHEMA raw;
CREATE TABLE raw.batch (
    batch_id uuid PRIMARY KEY,
    source text NOT NULL CHECK (source IN ('historical','national','points')),
    period text NOT NULL,
    scope text NOT NULL CHECK (scope IN ('partial','full')),
    fingerprint text NOT NULL CHECK (fingerprint ~ '^[0-9a-f]{64}$'),
    contract_version integer NOT NULL CHECK (contract_version = 1),
    row_count bigint NOT NULL CHECK (row_count > 0),
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    UNIQUE (source, period, scope, fingerprint),
    UNIQUE (source, period, scope, batch_id)
);
CREATE TABLE raw.ingestion_run (
    run_id uuid PRIMARY KEY,
    source text NOT NULL, period text NOT NULL,
    manifest_path text NOT NULL, manifest_sha256 text NOT NULL,
    validation jsonb NOT NULL,
    started_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    finished_at timestamptz,
    status text NOT NULL CHECK (status IN ('running','loaded','replayed','failed')),
    batch_id uuid REFERENCES raw.batch,
    inserted_rows bigint NOT NULL DEFAULT 0,
    error_category text
);
CREATE INDEX run_lookup ON raw.ingestion_run (source,period,started_at DESC);
CREATE TABLE raw.batch_file (
    batch_id uuid REFERENCES raw.batch,
    part integer CHECK (part > 0),
    archive_path text NOT NULL,
    sha256 text NOT NULL CHECK (sha256 ~ '^[0-9a-f]{64}$'),
    row_count bigint NOT NULL CHECK (row_count > 0),
    PRIMARY KEY (batch_id,part)
);
-- The composite FK makes partial publication impossible even via direct SQL.
CREATE TABLE raw.current_batch (
    source text, period text, scope text NOT NULL DEFAULT 'full' CHECK (scope='full'),
    batch_id uuid NOT NULL,
    PRIMARY KEY (source,period),
    FOREIGN KEY (source,period,scope,batch_id)
        REFERENCES raw.batch (source,period,scope,batch_id)
);
CREATE TABLE raw.historical_calls (
    batch_id uuid, part integer, row_no bigint CHECK (row_no > 0),
    datdep text, train_no text, relation text, train_serv text, ptcar_no text,
    thop1_cod text, line_no_dep text, real_time_arr text, real_time_dep text,
    planned_time_arr text, planned_time_dep text, delay_arr text, delay_dep text,
    circ_typ text, relation_direction text, ptcar_lg_nm_nl text, line_no_arr text,
    planned_date_arr text, planned_date_dep text, real_date_arr text, real_date_dep text,
    PRIMARY KEY (batch_id,part,row_no),
    FOREIGN KEY (batch_id,part) REFERENCES raw.batch_file
);
CREATE TABLE raw.national_monthly (
    batch_id uuid, part integer, row_no bigint CHECK (row_no > 0),
    payload jsonb NOT NULL CHECK (jsonb_typeof(payload)='object'),
    PRIMARY KEY (batch_id,part,row_no),
    FOREIGN KEY (batch_id,part) REFERENCES raw.batch_file
);
CREATE TABLE raw.operational_points (
    batch_id uuid, part integer, row_no bigint CHECK (row_no > 0),
    payload jsonb NOT NULL CHECK (jsonb_typeof(payload)='object'),
    PRIMARY KEY (batch_id,part,row_no),
    FOREIGN KEY (batch_id,part) REFERENCES raw.batch_file
);
CREATE VIEW raw.active_historical_calls AS SELECT t.* FROM raw.historical_calls t
    JOIN raw.current_batch c USING(batch_id) WHERE c.source='historical';
CREATE VIEW raw.active_national_monthly AS SELECT t.* FROM raw.national_monthly t
    JOIN raw.current_batch c USING(batch_id) WHERE c.source='national';
CREATE VIEW raw.active_operational_points AS SELECT t.* FROM raw.operational_points t
    JOIN raw.current_batch c USING(batch_id) WHERE c.source='points';

GRANT USAGE ON SCHEMA raw TO railway_ingest;
GRANT SELECT ON ALL TABLES IN SCHEMA raw TO railway_ingest;
GRANT INSERT ON raw.ingestion_run,raw.batch,raw.batch_file,raw.current_batch,
    raw.historical_calls,raw.national_monthly,raw.operational_points TO railway_ingest;
GRANT UPDATE (finished_at,status,batch_id,inserted_rows,error_category)
    ON raw.ingestion_run TO railway_ingest;
GRANT UPDATE (batch_id) ON raw.current_batch TO railway_ingest;
