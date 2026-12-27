-- Owner-approved inputs for 004, within a single transaction.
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
