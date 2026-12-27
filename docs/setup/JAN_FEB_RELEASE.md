# Mission 028 | January and February 2025 release

## Owner publication

The preflight rechecked January and both inactive February candidates with
ingestion.reconcile_month against the archived files and manifests.
[Owner command](../../scripts/publish_february.py) executed once with
`python -B -m scripts.publish_february --publish-2025-02` (2.177 s).
Do not replay this one-time migration or the pre-migration clone procedure
against the new state. The migration and activation committed together.

1. Lock inputs and verify the three original pointers and fingerprints.
2. Run [003](../../sql/raw/003_monthly_approvals.sql) to migrate the owner
   registry. Stage [the exact February request](../../sql/raw/005_february_request.sql)
   shared with the rehearsal, then run [004](../../sql/raw/004_publish_month.sql).
3. Verify scope, all five pointers, approval evidence, row counts, validated
   foreign keys and restricted writer grants before commit.

| Source | Period | Active UUID | Rows |
|---|---|---|---:|
| Historical | 2025-01 | fe92e716-01c7-4921-93b0-2ffbd3952f7d | 1,965,004 |
| Historical | 2025-02 | 108836c8-fef8-4abb-9e40-407b9069da21 | 1,522,221 |
| National | 2025-01 | be7be41e-5904-4705-af08-1f9f85a701e7 | 1 |
| National | 2025-02 | 86119f3d-0bee-4e29-bbd7-bcd8c3d80880 | 1 |
| Points | 2026-12-26 | 1612053e-27f8-4aba-8331-be7d8001dd8c | 1,359 |

Post-commit inspection confirmed the full-only check, composite source/period/
scope/batch FK and approved_version FK. railway_ingest cannot add approvals or
change pointers. Preserve prior evidence and use a new reviewed request for
later months. No source changes. The [February service context](../profiling/2025_02_HISTORICAL_PROFILE.md)
is explanatory only.

## Build and verification

From the repository root, use the ingestion environment for Python checks
and the isolated dbt environment for dbt. Do not refresh BI during a build.
The raw switch is atomic. The dbt replacements commit separately.

~~~powershell
.\.venv\Scripts\python.exe -B -X dev -W error -m unittest discover -s tests/unit
.\.venv\Scripts\python.exe -B -X dev -W error -m unittest discover -s tests/integration -v
.\.venv-dbt\Scripts\python.exe -B scripts/run_dbt.py build --no-use-colors
.\.venv\Scripts\python.exe -B -m scripts.bi_reader
.\.venv-dbt\Scripts\python.exe -B scripts/run_dbt.py docs generate --static --no-use-colors
.\.venv-dbt\Scripts\python.exe -B scripts/check_dbt_catalog.py
~~~

80 unit tests and 10 isolated PostgreSQL tests passed. dbt rebuilt 11 models,
78 tests passed and one warned. Zero errors or skips. Six January checks
remain tagged baseline_2025_01. Staging now selects the service month and
explicitly checks its pinned UUID. One baseline_2025_02 test covers February
and the cumulative counts. The remaining 72 include permanent contracts.
The refreshed catalog has 3 sources and 355 documented columns. The reader
queried all six tables, lacked write privileges and was denied raw and lab.

## Measured marts

Two threads, 126.29 s dbt command time including 125.45 s of model and test
execution. [Independent release SQL](../../sql/analysis/jan_feb_release.sql)
confirmed 3,487,225 distinct observation keys after joins, no broken links,
635 measured IDs, 59 service dates and a continuous calendar through March 1.
March has no service month or national row. Seven relation tuples lack direction.

| Table | Rows | Build seconds | Bytes |
|---|---:|---:|---:|
| dim_date | 60 | 4.13 | 8,192 |
| dim_month | 3 | 0.07 | 16,384 |
| dim_point | 1,359 | 0.07 | 688,128 |
| dim_relation | 286 | 0.52 | 73,728 |
| fct_observations | 3,487,225 | 24.43 | 1,852,325,888 |
| fct_national_monthly | 2 | 0.04 | 16,384 |

Total 1,853,128,704 bytes (1,767.28 MiB). The [benchmark](../../sql/analysis/m4ef_benchmark.sql)
matched all 59 daily results (4.959 s view, 0.949 s table) and all 528
January 13 point groups (0.776 s vs 0.150 s). Single local timings include
fetch. PostgreSQL storage cannot predict Power BI compression.

## Quality and BI checks

| Service month | Arrival / departure gaps | +50 s arrival / departure | Incomplete arrivals / departures | Distinct affected observations |
|---|---:|---:|---:|---:|
| January | 414,179 / 145,060 | 103,963 / 17 | 4 / 6 | 10 |
| February | 309,221 / 111,222 | 77,471 / 13 | 5 / 6 | 11 |
| Total | 723,400 / 256,282 | 181,434 / 30 | 9 / 12 | 21 |

The warning counts distinct observations with reported delay and incomplete
timestamps on either side. Both sides could fail on one row. Here the raw
overlap is zero. Keep both counts. No imputation or exclusion of service days.
See [weighted KPI controls](../../KPI_DICTIONARY.md) and [Power BI handoff](POWER_BI_CONNECTION.md).
The 185,243 / 204,496 national ratio agrees with February YTD at 90.59%.
Future interactive behavior still requires M5 validation.
