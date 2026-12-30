# Monthly operations and continuous integration

## Local checks

Run from the repository root with the existing ingestion environment, local
PostgreSQL, M1 reference archives, raw manifests and credentials outside Git.
The default mode checks an active pair against its archives and compares
monthly raw counts, delay metrics and national counts to marts. It neither
downloads nor publishes nor starts dbt.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.monthly --month 2025-12
```

This reconciled 2,066,672 December observations. The command seals 2025
against all other modes. It takes a session advisory lock across monthly
runs. Do not start legacy scripts or other builds concurrently.
Exit codes are 0 for success, 1 for a runtime failure and 2 for CLI misuse.
Check the console and ignored `data/ingestion/monthly/pipeline.log`.

## New month only, after explicit authorization

The commands below illustrate separate approval steps. Replace YYYY-MM
with a reviewed period. Never run these as an unattended sequence.

```powershell
$python = ".\.venv\Scripts\python.exe"
$month = "YYYY-MM"
& $python -B -m scripts.monthly --month $month --mode inspect
# Review source, limits, schema, size and prefix before enabling the gates.
& $python -B -m scripts.monthly --month $month --mode stage
# Review staged counts and hashes, close gates and pin the full CSV.
& $python -B -m scripts.monthly --month $month --mode review
# Only after the owner approves the exact pair
& $python -B -m scripts.monthly --month $month --mode publish --approve "<review digest>"
```

1. Inspect resolves the catalogue, checks HEAD and validates a 1 MiB
   prefix. For future files the default contract is 21 fields. If a reviewed
   file includes OP1_COD, set `columns = 22` under its monthly section in
   config/months.toml. Revalidate the retained prefix. Other schemas stop.
2. Set `versions` to a list containing the reviewed size in bytes and prefix
   SHA-256, following the existing TOML examples. Set integer `max_mib`
   to an authorized full-transfer ceiling covering the file, at most 599.
   Enable `full = true` and `load = true` only for that month. Stage reuses
   the catalogue and prefix, checks HEAD again, validates the national row
   and full history, loads inactive versions, then reconciles both.
   Transfer ceilings including retries are 5 MiB each for catalogue and
   national, 1 MiB prefix and up to 599 MiB full, 610 MiB maximum combined.
3. Check the stage output. Set both flags to false, retain versions and
   add `archived_sha256 = ["<full CSV SHA-256>"]`. Review checks archives,
   reports and SQL again. Its digest binds both UUIDs, period, fingerprints,
   manifest hashes, counts and empty predecessors. It identifies the reviewed
   request, not the approver. Keep owner approval separate and explicit.
4. Publish requires that digest and uses the existing owner transaction
   in sql/raw/004_publish_month.sql. Existing different selections are
   refused. A correction requires a separate reviewed release. A successful
   pair is followed by dbt build, reconciliation and the reader access check.
   Keep the existing dbt environment and local profile available.

## Recovery

Resume the failed mode for the same month. Never erase a transfer reservation
to bypass a budget. A reservation without a run ID requires investigation
of actual bytes and a new spending decision. Reused responses are verified.
Loads are idempotent. Validate that both pointers match after any interruption.
If dbt fails, raw may already be published and marts may be mixed. Suspend
refresh, fix the failure and repeat publish with the same digest. The same
pair is accepted without reinsertion. A success marker skips redundant builds
on replay but still runs final checks. It is not a freshness check for code
changes. Never use a marker as evidence of a separate build.

## GitHub Actions

[Railway checks](../../.github/workflows/ci.yml) runs on push and pull
request with read-only repository permissions, pip caching, a 15-minute
timeout and cancellation of superseded runs on each ref. Python 3.13 and
dbt use separate dependencies. The job checks tracked paths, syntax, an
offline plan, unit tests and synthetic integration tests. PostgreSQL 17.12
is disposable on the hosted runner's loopback interface. Credentials are
generated per job. No local database, external data or repository secrets
are required. The temporary dbt profile targets railway_ingestion_test.

All dbt models are parsed. Only intermediate_boundaries executes against
synthetic SQL values (delay thresholds, midnight and missing timestamps).
Real source tests, full builds, January/February baselines, monthly release
and Power BI remain local. The workflow never publishes.

Local verification covered 90 unit tests, 11 isolated integration tests,
dependency checks, dbt parse and the synthetic dbt test. Hosted installation
and execution remain unverified until the first GitHub run. No new month
was acquired or published to test orchestration.

## Desktop refresh

Only after a successful build, reconciliation and reader check, open Rail.pbip,
select Home > Refresh and approve only the expected read-only projection of
analytics_marts.fct_observations if prompted. Clear slicers, run
[annual.dax](../../powerbi/checks/annual.dax) in DAX Query View and compare
with [2025 targets](ANNUAL_2025.md). Check the three pages and both panels,
then save. The other SQL and DAX checks reproduce January–February only.
All four SQL files ran successfully. The newly scoped DAX queries still need
Desktop execution. The annual refresh itself was confirmed by the owner.
