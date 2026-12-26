# M3-G | Published January baseline and operations

## Approval record, 2026-12-27

Local analytical selection in railway_bi only. The owner approved the following
full versions. The SHA-256 batch fingerprint covers ordered lines of part
number, colon, part SHA-256 and LF. The [historical report](../profiling/2025_01_HISTORICAL_PROFILE.md)
also records the individual CSV digest and acquisition details.

| Source and period | Batch UUID | Batch fingerprint | Active rows |
| --- | --- | --- | ---: |
| Historical 2025-01 | fe92e716-01c7-4921-93b0-2ffbd3952f7d | 00ac8d75ba9e24d3738748a4af5a92c5df7126d46d444c4a79844f6e1e7bd192 | 1,965,004 |
| National 2025-01 | be7be41e-5904-4705-af08-1f9f85a701e7 | 39758bcb36259b56ae6824d237bd35721853d75c20a1c0c054d915e633d57229 | 1 |
| Points 2026-12-26 | 1612053e-27f8-4aba-8331-be7d8001dd8c | 912416925c3e69b8983ca8f83654dc0588035543a09f066ffc16472480e125c9 | 1,359 |

[Migration 002](../../sql/raw/002_publish_january.sql) ran once as owner in
a single transaction. It required an empty selection and exact batch,
manifest, validation and file evidence. It locked writers, added a UUID
allowlist before retiring historical_hold, kept the full-scope constraint
and composite foreign key, and checked all view counts before commit.
The ingestion login lost INSERT and UPDATE rights on current_batch.
Main load rejects --publish. Replays never switch pointers. Any replacement
requires new approval and a reviewed migration. Do not rerun 002 on a live
selection. On a rebuild, newly generated UUIDs require a fresh approval even
when fingerprints match. Keep the local database backup and immutable
archives together with manifests and validation reports.

## Offline archive replay and checks

From the repository root with the existing PostgreSQL service running,
use the ignored local .env. These commands do not call the source APIs.
The test target remains the default. Never use pilot setup on main.

```powershell
$py = ".\.venv\Scripts\python.exe"
$hist = "data/ingestion/manifests/7fae6aa4bd7c4c0b8eaeb6408326c3b6.json"
$nat = "data/ingestion/manifests/23d540372caf4d179d8a994cfed6c5eb.json"
& $py -m ingestion validate --m1
& $py -m ingestion validate --manifest $hist
& $py -m ingestion validate --manifest $nat
& $py -m ingestion load --target main --manifest $hist
& $py -m ingestion load --target main --manifest $nat
& $py -m ingestion load --target main --m1-points
& $py -m ingestion status --target main --source historical --month 2025-01
& $py -m ingestion status --target main --source national --month 2025-01
& $py -m ingestion status --target main --source points --snapshot 2026-12-26
& $py -m ingestion.reconcile_january
& $py -B -X dev -W error -m unittest discover -s tests/unit
& $py -B -X dev -W error -m unittest discover -s tests/integration -v
```

Run individually and stop at any nonzero exit. Expect three replayed results,
zero inserts and exactly the versions above. The January reconciliation
is deliberately tied to this three-version inventory. It checks selections,
source hashes, JSON records, daily counts, blank fields, delays, geography
and code distributions. It must be revised before additional versions arrive.

Measured M3-G validation took 40.38 s. Replaying all three via the same
Python loaders including preflight took 40.94 s. Database paths took
0.3583, 0.0093 and 0.0116 s respectively. The SQL reconciliation took
13.32 s. All 72 unit and 7 isolated integration tests passed. The initial
314.23 MiB file required 21.221 s on the load path after preflight and
45.24 MiB peak Python working set across loads. Measurements are local.
A separate post-replay read-only check compared all 41,265,084 active CSV
values in 10.699 s with zero differences using the ordered cursor method
in the historical report. Lab counts remained 100, 1 and 1,359. The pilot
retained the same three UUIDs and two active pointers.

## Incident recovery

1. Stop on a failed check. Record the command, error class, target, run ID,
   period and current pointers. Avoid logging credentials. Review status and
   raw.ingestion_run. Failures before database preflight may only appear on stderr.
2. Check for an active process before handling a stale running attempt, lock
   or .part file. A lock conflict warrants waiting for the writer to finish.
   On interruption inspect committed batch, file counts and active selection
   before retrying. Failed transactions roll back. Never manually mark success.
3. Keep residual .part files outside validation and loading. Inventory path,
   size and time. After confirming the writer has stopped, isolate for review.
   Never rename to a completed archive or automatically delete. A new fetch
   needs an approved remaining budget. No byte-range resume is implemented.
4. For an archive without a manifest, retain its bytes and recompute SHA-256.
   Recover the original matching evidence from backup. Never invent retrieval
   metadata. If evidence is unavailable, quarantine and seek approval for a
   fresh acquisition. If validation or a report differs, preserve both results
   and investigate before replay. No residual parts or orphaned M3 archives
   were found at this closeout.
5. For a publication failure verify rollback and the prior pointers in a
   new session. For an already committed release use a separately approved
   compensating transaction. Keep all versions and the Docker volume.

## Gates for additional months

Review URL resolution and file naming, byte budgets across attempts, storage
including WAL and temporary tables, encoding, quotes, header drift, null
markers, dates and clocks including overnight events, month length, exceptional
days and point coverage. Replace the January-only size and prefix evidence
with period-specific controls. Review CLI, input, main load and publication
guards together. Scope SQL by selected batch and period before adding versions.
Test revised files, duplicate pages, missing dates and overlaps with daily data.
Repeat validation, isolated tests, SQL checks and approval for each release.

## M4 handoff (design questions only)

| Read-only source | Grain and open questions |
| --- | --- |
| raw.active_historical_calls | One recorded call. Keep batch, part and row number for provenance. Test service date, number, operator, direction and repeated points before defining a journey. Decide whether journeys need a separate fact. |
| raw.active_national_monthly | One published national aggregate per reporting month. Keep separate from calls. Establish numerator, denominator, timing threshold, neutralisation, population and rounding before any comparison. Never repeat the monthly value per call. |
| raw.active_operational_points | One point per capture and identifier. Test uniqueness and left-join cardinality. PTCAR_NO to ptcarid is a candidate. Check temporal validity and classification before identifying commercial stations. |

Plan separate service and event date roles, point, relation and train
dimensions. Parse DDMMMYYYY and variable-width clocks in staging, including
midnight crossings and timezone policy. Preserve the reported signed delay,
recalculate only from complete timestamps and flag differences. Distinguish
absent, null, empty and zero values. Do not infer cancellations. Document
analytical KPIs separately from official measures. Add a sourced event calendar
with overlap safeguards for disruptions such as January 13. No dbt objects
or transformation schemas were created in M3.
