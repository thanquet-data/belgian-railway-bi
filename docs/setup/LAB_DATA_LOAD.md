# M2-D | Load the M1 snapshot into PostgreSQL

## Run from the repository root

Use the [local database](LOCAL_DATABASE.md), its original single-line
`.env` and all 17 [archived JSON files](../profiling/SAMPLE_MANIFEST.md).
The files are local and excluded from Git. A clone alone is insufficient.
Keep the manifest's paths, hash lines and page table format intact.
On a fresh Python 3.13 environment install the pinned packages once:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Start the service if necessary. Run the same command twice to test replay.

```powershell
docker compose up -d --wait db
.\.venv\Scripts\python.exe -B scripts\load_lab.py
.\.venv\Scripts\python.exe -B scripts\load_lab.py
```

The [loader](../../scripts/load_lab.py) connects to railway_bi at
127.0.0.1:5432 as the existing local railway_admin role. It reads the
password privately. Do not paste the contents of .env into commands or logs.

## How the load works

1. Check SHA-256 and result counts before connecting. Read the verified
   bytes into memory. Skip the 50-point preview after verification because
   the 14 full pages already include these points.
2. Execute [CREATE TABLE statements](../../sql/lab/create_tables.sql) inside
   the same transaction as the inserts. Existing tables are left in place.
   The loader does not migrate an incompatible table definition.
3. Each JSON results array becomes rows. WITH ORDINALITY assigns positions
   starting at 1 per file. jsonb_populate_record matches source keys to
   column names. Psycopg passes values as parameters.
4. The primary key (source_file, source_row) identifies a position in this
   fixed archive. It allows repeated train numbers, names and even identical
   observations at different positions. Source positions must be positive.
   File hash and source record are required. No business key is enforced.
5. ON CONFLICT skips previously inserted positions. The script compares
   stored hashes, JSON records and typed columns with the verified input,
   including skipped rows. An unexpected count or mismatch raises an error.
   Leaving the connection context normally commits all three tables together.
   An uncaught error rolls back changes in this run. Investigate discrepancies
   before retrying. The loader never clears tables or overwrites conflicting rows.

## Types and limits

- TEXT keeps identifiers, codes, names and the source year/month precision.
  DATE and TIME retain separate local calendar and clock values without
  assuming a time zone. INTEGER preserves signed delay seconds.
- BIGINT stores monthly counts and minutes. NUMERIC accepts published decimal
  percentages directly from JSON without a Python floating-point conversion.
- JSONB keeps geographic objects and the full source record for inspection.
  It normalizes JSON formatting. Only the original files preserve exact bytes.
  A SQL NULL is unknown, zero is measured. The source object distinguishes a
  missing key from an explicit JSON null. This snapshot expects all documented
  keys present. Missing or extra keys fail the full-record comparison.
- This is a fixed lab snapshot, not an incremental importer. New files,
  changed hashes or schemas require review. The daily sample is one relation
  on Christmas Day 2026. The monthly record is an independent January 2025
  aggregate. No historical stop CSV, joins or inferred journey keys are used.

## Independent checks

Use a separate psql session to see only committed rows.

```powershell
docker compose exec db psql -X -U railway_admin -d railway_bi
```

```sql
SELECT count(*) AS stops,
       count(*) FILTER (WHERE delay_arr IS NULL) AS missing_arr,
       count(*) FILTER (WHERE delay_arr < 0) AS early_arr,
       count(*) FILTER (WHERE delay_dep < 0) AS early_dep,
       count(*) FILTER (WHERE delay_arr - extract(epoch FROM
         ((real_date_arr + real_time_arr) -
          (planned_date_arr + planned_time_arr))) = 50) AS gap50
FROM lab.train_stop_observations;

SELECT count(*) AS months, min(maand) AS period
FROM lab.monthly_punctuality;

SELECT count(*) AS points, count(DISTINCT ptcarid) AS ids,
       count(DISTINCT source_file) AS pages,
       count(*) FILTER (WHERE source_file LIKE '%sample%') AS preview
FROM lab.operational_points;
```

Exit with `\q`. Checks ran with Python 3.13.17, Psycopg 3.3.11 and
PostgreSQL 17.12. The initial lab schema was empty.

| Run | Inserted | Stops | Months | Points |
| --- | ---: | ---: | ---: | ---: |
| First | 1,460 | 100 | 1 | 1,359 |
| Replay | 0 | 100 | 1 | 1,359 |

Both checks returned 8 null arrival delays, 9 early arrivals, 2 early
departures and 16 unexplained +50 second arrival differences. January
2025 was present. The reference had 1,359 distinct IDs, 14 pages and
zero preview rows. These checks reproduce the [M1 findings](../profiling/M1_SUMMARY.md).
