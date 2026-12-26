"""Load only the fixed M1 snapshot. Run from PowerShell with the project venv."""

import hashlib
import json
import re
from pathlib import Path

import psycopg
from psycopg import sql

ROOT = Path(__file__).resolve().parents[1]
PAGES = "data/raw/operational_points/full_20261226/"
EXPECTED = {"train_stop_observations": 100, "monthly_punctuality": 1,
            "operational_points": 1359}


def verified_files():
    # Read the three sample hashes and the page table from the M1 manifest.
    manifest = (ROOT / "docs/profiling/SAMPLE_MANIFEST.md").read_text("utf8")
    samples = re.findall(r"`(data/raw/[^\n]+\.json)`\n- `([a-f0-9]{64})`", manifest)
    pages = re.findall(r"^\| (\d{4}\.json) .*?`([a-f0-9]{64})`", manifest, re.M)
    hashes = dict(samples)
    for name, digest in pages:
        hashes[PAGES + name] = digest

    # Explicit file list prevents appending the first 50 points a second time.
    files = {
        "data/raw/daily_punctuality/sample_20261226.json": ("train_stop_observations", 100),
        "data/raw/monthly_punctuality/sample_20261226.json": ("monthly_punctuality", 1),
        "data/raw/operational_points/sample_20261226.json": (None, 50),
    }
    for offset in range(0, 1359, 100):
        files[PAGES + f"{offset:04}.json"] = ("operational_points", min(100, 1359 - offset))

    batches = []
    for path, (table, count) in files.items():
        data = (ROOT / path).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if digest != hashes.get(path):
            raise ValueError(f"Missing or incorrect manifest hash: {path}")
        if len(json.loads(data)["results"]) != count:
            raise ValueError(f"Unexpected record count: {path}")
        if table:
            batches.append((table, path, digest, data.decode("utf8")))
    print("Verified 17 files. Loading 16, excluding the 50-point preview.")
    return batches


def load_file(conn, table, path, digest, document):
    # PostgreSQL reads the original JSON text directly to preserve decimal precision.
    # WITH ORDINALITY numbers the records from 1. Match JSON keys to SQL columns.
    statement = sql.SQL("""
        INSERT INTO {table}
        SELECT typed.*
        FROM jsonb_array_elements(%s::jsonb -> 'results')
             WITH ORDINALITY AS item(record, position)
        CROSS JOIN LATERAL jsonb_populate_record(
            NULL::{table}, record || jsonb_build_object(
                'source_file', %s::text, 'source_sha256', %s::text,
                'source_row', position, 'source_record', record
            )
        ) AS typed
        ON CONFLICT (source_file, source_row) DO NOTHING
    """).format(table=sql.Identifier("lab", table))
    inserted = conn.execute(statement, (document, path, digest)).rowcount

    # Check skipped rows too. A conflicting or edited record must fail the batch.
    check = sql.SQL("""
        SELECT count(*) FROM {table} AS t
        WHERE source_file = %s AND source_sha256 = %s
          AND source_record = (%s::jsonb -> 'results' -> (source_row - 1))
          AND to_jsonb(t) - ARRAY['source_file','source_sha256','source_row','source_record']
              = source_record
    """).format(table=sql.Identifier("lab", table))
    matched = conn.execute(check, (path, digest, document)).fetchone()[0]
    if matched != len(json.loads(document)["results"]):
        raise ValueError(f"Stored values differ from {path}")
    return inserted


def main():
    batches = verified_files()
    # Read only the lab credential, even when other roles have separate passwords.
    password = next((line.split("=", 1)[1] for line in (ROOT / ".env").read_text("utf8").splitlines()
                     if line.startswith("RAILWAY_DB_PASSWORD=")), "")
    if not password:
        raise ValueError("Check the M2-C .env file")

    # One transaction includes the DDL, all inserts and all checks.
    with psycopg.connect(host="127.0.0.1", port=5432, dbname="railway_bi",
                         user="railway_admin", password=password, connect_timeout=5) as conn:
        conn.execute((ROOT / "sql/lab/create_tables.sql").read_text("utf8"))
        inserted = 0
        for batch in batches:
            inserted += load_file(conn, *batch)
        for table, expected in EXPECTED.items():
            query = sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier("lab", table))
            count = conn.execute(query).fetchone()[0]
            if count != expected:
                raise ValueError(f"{table}: expected {expected}, found {count}")
            print(f"{table}: {count}")
    print(f"Committed. New rows: {inserted}")


if __name__ == "__main__":
    main()
