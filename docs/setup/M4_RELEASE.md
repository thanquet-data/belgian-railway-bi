# M4-G | January warehouse release evidence

## Local release sequence

Keep the three approved active versions fixed. Suspend Power BI refresh
before starting. Each model commits separately. On any failure keep the
previous import and rebuild after diagnosing the issue. Release only after
reviewing test results, reconciling the marts and checking reader access.

~~~powershell
.\.venv\Scripts\python.exe -B -X dev -W error -m unittest discover -s tests/unit
.\.venv\Scripts\python.exe -B -X dev -W error -m unittest discover -s tests/integration -v
.\.venv-dbt\Scripts\python.exe -B scripts/run_dbt.py build --no-use-colors
.\.venv\Scripts\python.exe -B -m scripts.bi_reader
~~~

Stop on any nonzero exit code. Run [independent SQL](../../sql/analysis/m4g_release.sql)
as railway_dbt on railway_bi and [generate local documentation](DBT_PLAN.md#m4-g-local-documentation-and-graph).

72 unit tests passed in 2.539 s. All seven integration tests passed in
0.308 s using synthetic fixtures, an explicit railway_ingestion_test
database assertion and forced rollback. Never point those tests at railway_bi.

| Build | dbt command | Model and test execution | Observation table |
|---|---:|---:|---:|
| Original | 84.71 s | 83.40 s | 14.81 s |
| After authorized reader bootstrap | 80.91 s | 79.98 s | 14.53 s |

Each build used two threads. Three sources were checked, five views and six
tables rebuilt. 76 of 77 tests passed with one expected staging_delay_without_clock
warning and zero errors or skips. The 87 dbt successes include 11 models.
Both before and after the second build the reader could query all six marts,
had no effective mart write privileges and was denied direct reads on raw
and lab. Default SELECT for railway_dbt was verified. No Power BI client was used.

The regenerated catalog and manifest covered 11 models, three sources, 355
documented columns and 77 tests. Six tests carry baseline_2025_01 across
source, staging, intermediate and mart layers. The other 71 include synthetic
boundary cases and current reference contracts. Date literals in synthetic
cases do not constrain active months. Use --select tag:baseline_2025_01
or --exclude tag:baseline_2025_01 with dbt test for diagnostics. Keep both
groups in the full build.

## Independent reconciliation after rebuild

SQL ran in a repeatable read-only snapshot (15.65 s including client startup).
Active raw counts were 1,965,004 calls, one national row and 1,359 points.
All 1,965,004 distinct observation keys survived dimension joins. Zero
source identity differences or broken links. All dimension keys were unique.
628 points matched one 2026-12-26 capture. 282 relations included six missing
directions. 15,502 January 13 records and 355 February 1 event rows remain.
The calendar spans 32 days and two months. Only January has a national row.

| Side | Eligible | Under six | Major | Positive seconds / count | Mismatches | +50 s | Missing clocks |
|---|---:|---:|---:|---|---:|---:|---:|
| Arrival | 1,869,060 | 1,712,336 | 42,052 | 242,779,080 / 1,350,016 | 414,179 | 103,963 | 4 |
| Departure | 1,869,225 | 1,715,756 | 41,040 | 240,459,879 / 1,508,248 | 145,060 | 17 | 6 |

Zero disagreements between recomputed eligibility, threshold flags and gaps
and the stored fields. Official January figures are 105,054 / 115,021
(91.33%) and 107,705 neutralized (93.64%). February has zero national rows.
See the [Power BI handoff](POWER_BI_CONNECTION.md) for limitations.

## Multi-month readiness

1. **Before acquisition**, replace January guards in ingestion/__main__.py,
   sources.py, validate.py and inputs.py with an explicit approved period list,
   per-file prefix evidence, shared byte ceilings and per-month schema checks.
   Test missing catalogue entries, duplicates, leap days, changed columns,
   truncation, cross-month events and corrected batches with synthetic fixtures.
   Keep the existing guards until a release is authorized.
2. **Before loading and publication**, adapt ingestion/load.py and the
   January reconciliation code. The approved_m3_versions constraint in
   sql/raw/002_publish_january.sql pins three UUIDs. Use a reviewed migration
   with explicit approved batch, hash and validation evidence per source and
   period. Preserve full-only selection, restricted writer rights, history and
   atomic pointer changes. Reconcile each month and the combined release.
3. **Before BI refresh**, test one approved point version per service month,
   enforce historical and national coverage separately and check all join
   cardinalities. Keep the six January regressions on their frozen scope.
   Review the snapshot-specific assertions when changing reference versions.
   Do not generate national rows from calendar coverage. Recheck daily counts,
   monthly ratios and YTD boundaries. Never average rates across months.
4. **Capacity scenario only** — twelve January-sized files would yield
   23,580,048 calls and roughly 11.7 GiB of PostgreSQL marts at similar row
   width. Allow additional room for raw, temporary replacements, sort files
   and WAL. This does not predict Power BI compression. Measure dictionary
   size, peak refresh RAM, duration and report latency at two, six and twelve
   months. Remove unused fields before considering incremental partitions,
   integer surrogate mappings or DirectQuery. Test corrected-month refresh
   and stable keys before adopting incremental processing.
