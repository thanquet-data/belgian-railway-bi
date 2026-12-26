-- M2-D: only file and position identify an archived record.
-- All source fields remain nullable. No business key is assumed.
CREATE TABLE IF NOT EXISTS lab.train_stop_observations (
    source_file TEXT NOT NULL,
    source_sha256 TEXT NOT NULL,
    source_row INTEGER NOT NULL CHECK (source_row > 0),
    source_record JSONB NOT NULL,
    datdep DATE,
    train_no TEXT,
    relation TEXT,
    train_serv TEXT,
    line_no_dep TEXT,
    real_time_arr TIME,
    real_time_dep TIME,
    planned_time_arr TIME,
    planned_time_dep TIME,
    delay_arr INTEGER,  -- signed seconds
    delay_dep INTEGER,
    relation_direction TEXT,
    ptcar_lg_nm_nl TEXT,
    line_no_arr TEXT,
    planned_date_arr DATE,
    planned_date_dep DATE,
    real_date_arr DATE,
    real_date_dep DATE,
    PRIMARY KEY (source_file, source_row)
);

CREATE TABLE IF NOT EXISTS lab.monthly_punctuality (
    source_file TEXT NOT NULL,
    source_sha256 TEXT NOT NULL,
    source_row INTEGER NOT NULL CHECK (source_row > 0),
    source_record JSONB NOT NULL,
    jaar TEXT,  -- preserve YYYY and YYYY-MM without inventing a day
    maand TEXT,
    regelmaat NUMERIC,
    tel BIGINT,
    reg BIGINT,
    min_rt BIGINT,
    regelmaatneutralisatie NUMERIC,
    reg_neutr BIGINT,
    tel_ytd BIGINT,
    reg_ytd BIGINT,
    regelmaat_ytd NUMERIC,
    PRIMARY KEY (source_file, source_row)
);

CREATE TABLE IF NOT EXISTS lab.operational_points (
    source_file TEXT NOT NULL,
    source_sha256 TEXT NOT NULL,
    source_row INTEGER NOT NULL CHECK (source_row > 0),
    source_record JSONB NOT NULL,
    geo_point_2d JSONB,
    geo_shape JSONB,
    ptcarid TEXT,
    taftapcode TEXT,
    symbolicname TEXT,
    shortnamefrench TEXT,
    shortnamedutch TEXT,
    longnamefrench TEXT,
    longnamedutch TEXT,
    commercialshortnamefrench TEXT,
    commercialshortnamedutch TEXT,
    commercialmiddlenamefrench TEXT,
    commercialmiddlenamedutch TEXT,
    commerciallongnamefrench TEXT,
    commerciallongnamedutch TEXT,
    classification TEXT,
    class_en TEXT,
    class_fr TEXT,
    PRIMARY KEY (source_file, source_row)
);
