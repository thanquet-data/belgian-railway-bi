# M3-E | Local raw pilot

Run from the repository root with the existing Python 3.13 environment,
Psycopg 3.3.11 and local PostgreSQL 17.12. This pilot uses only
`railway_ingestion_test` at 127.0.0.1 port 5432. No daily table until M6.

## Setup (already completed here)

For a fresh local cluster follow [local setup](LOCAL_DATABASE.md). Start with
only RAILWAY_DB_PASSWORD in the ignored .env file. The second placeholder
in .env.example documents a generated value. Omit that line before setup.

```powershell
$py = ".\.venv\Scripts\python.exe"
git check-ignore .env
& $py -m ingestion.database --target test
```

Only run setup once with authorization. It creates a cluster login with
a generated password saved in .env, creates the test database and applies
[001_raw.sql](../../sql/raw/001_raw.sql) as railway_admin. Role creation and
CREATE DATABASE are separate operations. On interruption inspect existing
objects and .env before recovery. The bootstrap refuses existing names.
Keep secrets and connection output private. Never commit .env.

The loader connects as railway_ingest. Its raw grants cover schema usage,
reads, inserts and updates to run outcome columns and the current pointer.
It uses PostgreSQL's temporary table permission. No schema creation, raw
payload updates or deletes are granted. Default PUBLIC privileges elsewhere
in the cluster have not been changed. The CLI has no database override.

## Replay the local pilot

Requires the original M1 inventory and [M3-D files](../profiling/HISTORICAL_SCHEMA.md)
including matching reports under data/ingestion/reports. These are local,
ignored inputs. No command below downloads data.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m ingestion load --manifest data/ingestion/manifests/d3b426b86d764961955e61250b564e0b.json
& $py -m ingestion load --manifest data/ingestion/manifests/23d540372caf4d179d8a994cfed6c5eb.json --publish
& $py -m ingestion load --m1-points --publish
& $py -m ingestion status --source historical --month 2025-01
& $py -m ingestion status --source national --month 2025-01
& $py -m ingestion status --source points --snapshot 2026-12-26
& $py -m ingestion.reconcile
```

Review each new version before using --publish. By default load retains
a version without changing the selection. Replaying a reviewed full version
with --publish selects it, including an older version if explicitly requested.
A partial load is never eligible. Keep full historical data in the [main workflow](../profiling/2025_01_HISTORICAL_PROFILE.md). Status shows the latest 50 attempts for that period with their current
selection state. An empty list means no recorded attempts. Exit 0 indicates
success, 1 indicates load or validation failure and 2 means invalid CLI syntax.

## Provenance and storage

- Preflight reruns validation and compares the saved report, including
  manifest hash. Historical data must match its archived catalogue URL and
  period. Preflight failures occur before a database attempt. Use validate
  to inspect blocked records. The M1 adapter rechecks the Markdown inventory
  and pagination in memory, using only the 14 full snapshot pages. Its date
  is the actual capture date. No acquisition run ID is invented.
- ingestion_run records a UUID per database attempt, UTC-aware times, the
  manifest reference and hash, JSONB report, outcome and inserted count.
  A lookup index serves recent attempts by source and period.
- batch represents an immutable version. A unique index covers source,
  period, scope and SHA-256 of ordered lines of part number, colon, file
  hash and LF. batch_file records original relative paths, hashes and counts.
  current_batch has one pointer per source and period. Its composite foreign
  key includes scope constrained to full. Use active_* views for current data.
- The three observation tables use (batch_id, part, row_no) primary keys
  and technical file references. Positions start at one within each part.
  No business identifier is unique by assumption. Only technical indexes
  are created. Historical CSV fields use 21 text columns including empty
  strings, original dates, signed delays and codes. API records use JSONB
  payloads. Read string IDs with payload->>'ptcarid'. JSONB preserves JSON
  nulls and numeric precision but changes formatting. Exact bytes stay in
  the archives. The later point snapshot cannot establish historical validity.
- A transaction-scoped advisory lock per source and period refuses competing
  writers immediately. Retry after the other transaction finishes. Recheck
  ordered file hashes and stored counts on replay. A new load streams CSV
  records or one bounded JSON page at a time into a temporary COPY table.
  PostgreSQL expands JSON with ordinality. Rehash files after COPY. Check
  per-part counts and contiguous positions before commit. Rollback restores
  the previous pointer and discards new rows and metadata. Diagnostic run
  updates occur separately on failure. Investigate interrupted running
  attempts before retrying. No automatic cleanup or background retry.

## Verification on 2026-12-26

```powershell
& $py -B -X dev -W error -m unittest discover -s tests/unit
& $py -B -X dev -W error -m unittest discover -s tests/integration -v
```

67 unit and 7 PostgreSQL integration tests passed. Integration tests require
the isolated schema and role. Synthetic 2099-12 fixtures run in rollback-only
outer transactions. Tests cover two overlapping sessions, corrupted input,
a COPY error, failure after insert, revision selection, partial publication
at both layers and permissions. CI can provision a disposable local cluster
with the same names and run these tests without M1 files. No CI job installed.

| Input | First inserts | First load seconds | First replay seconds | Second replay inserts |
| --- | ---: | ---: | ---: | ---: |
| Historical partial | 6091 | 0.0982 | 0.0141 | 0 |
| National full | 1 | 0.0163 | 0.0106 | 0 |
| Points snapshot | 1359 | 0.0602 | 0.0132 | 0 |

Both replays inserted zero observations. Timers cover the run log through
commit, excluding CLI startup, offline validation and connection. Total
raw relation bytes including indexes and TOAST were 3,440,640 after first
replay and 3,448,832 after tests and second replay. This excludes WAL,
temporary storage and archives. Do not extrapolate to the month.

[Independent SQL](../../sql/raw/reconcile.sql) passed 23 checks on three
versions and 16 parts. It assumes exactly this pilot inventory. It reproduced
288 point IDs, 265 train numbers, 6,091 January 1 calls and exact ID and
Dutch name matches, 543 empty codes, 263/260 blank delays, 64/121 zero
delays, 2,119/1,269 negative values, 1,589/519 timestamp differences and
280/0 differences of +50 seconds (arrival/departure). It confirmed zero
active historical calls, 1,359 distinct active points and one January
national observation with reg 105054, tel 115021 and rate 91.33% rounded.
These diagnostics imply no correction, business key or network-wide KPI.
