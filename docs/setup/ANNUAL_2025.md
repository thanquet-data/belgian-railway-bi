# 2025 release | Mission 036

The owner authorized ten additional monthly pairs. January, February and
the 26 December 2026 reference are pinned. The local ingestion state lives
under ignored data/ingestion/annual_2025. Never delete reservations to retry.
An unresolved reservation blocks a new transfer until its spend is known.

## Preflight and observed schema change

All ten catalogue lookups and CSV HEAD requests succeeded on 29 December 2026.
The announced CSV bodies total 3,041.15 MiB. Each period reserves 1 MiB
for a mandatory range check and 599 MiB for full attempts. Each of the two
API resources per month has a 5 MiB cap. HEAD transfers no data body.
Git 2.56.1, Python 3.13.17, Docker Engine 29.10.2, PostgreSQL 17.12,
dbt Core 1.11.17 and dbt-postgres 1.11.0. Host free disk 628.6 GiB,
RAM available 6.38 GiB, Docker memory capacity 15.16 GiB. At baseline
raw used 1,052,925,952 bytes and marts 1,853,128,704. Planning envelope
60 GiB including 6 GiB archives, 8 GiB raw, 14 GiB marts and 32 GiB
headroom for temporary copies, WAL, sorts and build overlap.

The 21-field reader rejected all September–December prefixes before any
full transfer for these months. The original columns remain, in a new order,
with one additional OP1_COD alongside THOP1_COD. The first complete records
include distinct codes and empty fields. No operator semantics inferred.
The four original blocked reports and prefixes remain available. March–August
had already staged 11,040,187 inactive calls and six national records.
All ten national observations passed standalone validation. No partial year
may be activated. The original 80 unit and 10 isolated integration tests passed.

## Release evidence

With owner approval, migration 006 adds nullable text to raw and exposes it
through the active view. NULL means absent column, '' means present but empty.
The reader checks the exact monthly field set and COPY uses named fields.
The new code stays in raw. No KPI or reference snapshot changed.
After the change, 82 unit and 11 isolated integration tests passed.
A resumed run reused archived prefixes. All ten full hashes were pinned,
all ten prefixes matched and no rows were rejected. All new point IDs
matched the snapshot. Month gates for March to December are closed.

The raw candidate check used explicit batch IDs and recomputed eligibility
before publication. The owner transaction reused 004 for each pair under lock,
checked all 25 active approvals and kept the five previous IDs and fingerprints.
Commit took 42.81 s including in-transaction checks. This covers raw only.
dbt replaces models separately. Never refresh during a build or after failure.

## Monthly reconciliation and Power BI targets

A and D use eligible arrivals and departures respectively. Under six minutes
means published delay <360 seconds. Major means >=900 seconds. Mean includes
only positive eligible arrival delays. National uses monthly reg / tel.
All total rates use pooled counts. Rows are observations, not journeys.

| Service | Days | Rows | Eligible A | A <6 % | Major A % | D <6 % | National % | Mean A+ min | CSV MiB | GET s | Check s | Load s | SQL s | Stage s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2025-01 | 31 | 1965004 | 1869060 | 91.61 | 2.25 | 91.79 | 91.33 | 3.00 | 314.23 | — | — | — | — | — |
| 2025-02 | 28 | 1522221 | 1444750 | 89.68 | 2.93 | 89.87 | 89.62 | 3.41 | 242.83 | — | — | — | — | — |
| 2025-03 | 31 | 1643548 | 1559568 | 91.29 | 2.42 | 91.44 | 91.89 | 3.10 | 262.28 | 28.90 | 83.93 | 20.96 | 16.68 | 152.09 |
| 2025-04 | 30 | 1770587 | 1682641 | 91.55 | 2.45 | 91.66 | 91.72 | 3.09 | 282.70 | 34.93 | 90.02 | 24.53 | 18.30 | 169.20 |
| 2025-05 | 31 | 1919566 | 1825593 | 91.33 | 2.46 | 91.46 | 91.52 | 3.09 | 307.00 | 38.04 | 95.91 | 24.19 | 18.97 | 178.39 |
| 2025-06 | 30 | 1927765 | 1833399 | 90.86 | 2.50 | 91.00 | 90.88 | 3.18 | 307.96 | 37.29 | 96.75 | 23.72 | 18.20 | 178.41 |
| 2025-07 | 31 | 1916850 | 1822921 | 93.01 | 2.26 | 93.08 | 93.39 | 2.87 | 307.07 | 35.84 | 97.25 | 23.80 | 18.13 | 176.97 |
| 2025-08 | 31 | 1861871 | 1770020 | 93.43 | 2.20 | 93.51 | 93.76 | 2.82 | 297.52 | 38.74 | 95.93 | 22.73 | 17.69 | 176.75 |
| 2025-09 | 30 | 2015606 | 1917969 | 91.91 | 2.19 | 92.04 | 91.98 | 2.92 | 325.88 | 50.83 | 113.14 | 26.63 | 21.75 | 212.54 |
| 2025-10 | 31 | 2060066 | 1957224 | 89.71 | 2.79 | 89.90 | 89.78 | 3.28 | 332.46 | 45.08 | 117.50 | 26.90 | 21.51 | 211.24 |
| 2025-11 | 30 | 1757601 | 1669919 | 91.75 | 2.09 | 91.88 | 91.57 | 2.92 | 284.22 | 42.21 | 100.49 | 23.41 | 18.51 | 184.92 |
| 2025-12 | 31 | 2066672 | 1969094 | 93.22 | 1.99 | 93.31 | 93.22 | 2.73 | 334.06 | 47.29 | 117.69 | 26.96 | 21.79 | 214.00 |
| Total | 365 | 22427357 | 21322158 | 91.65 | 2.37 | 91.78 | 91.75 | 3.03 | 3598.21 | 399.14 | 1008.61 | 243.83 | 191.52 | 1854.49 |

Timing totals cover the ten new months only. GET measures full CSV transfers.
Check includes initial full CSV and national validation plus their pre-load
rechecks. Load includes both transactions. SQL measures monthly reconciliation.
Stage is elapsed time inside successful staging runs and overlaps these columns.
It excludes preflight, earlier blocked work, owner decisions and the annual build.
The four later months reused some prior work, so columns need not add up.
All 40 successful body transfers took 417.62 s combined. Ten full CSVs used
3,188,877,318 bytes in ten attempts. Including prefixes, 3,199,363,078 bytes
(3,051.15 MiB of 6,000, largest month 335.06 MiB of 600). Catalogue and
national bodies used 4,514 bytes of 100 MiB. Budgets measure HTTP bodies.
CSV MiB excludes prefixes, JSON, reports and manifests.

## Execution sequence

From the repository root with the ingestion environment active, the one-time
steps were `python -m scripts.annual_2025` for preflight and
`python -m scripts.annual_2025 --stage` for sequential processing.
The approved migration [006](../../sql/raw/006_op1_cod.sql) ran once before
resuming. Reuse local state after interruption. Check reservations, database
commits, file hashes and gate state before retrying. Never reopen an approved
month automatically. The following sequence documents the release, not a
scheduled job. Candidate and publication steps require the original five pointers.

```powershell
python -m scripts.check_annual candidates
python -m scripts.publish_2025 --publish-2025
.\.venv-dbt\Scripts\python.exe -B scripts/run_dbt.py build --no-use-colors
python -m scripts.check_annual marts
python -m scripts.bi_reader
```

## Independent checks and limitations

[Candidate SQL](../../sql/analysis/annual_candidates.sql) and
[mart SQL](../../sql/analysis/annual_marts.sql) agreed month by month on all
13 compared fields. All national monthly counts matched raw. January and
February retained their baseline KPIs. Monthly reg and tel sums matched each
published running count. December YTD is 91.7489%. Never add YTD values.

- 19,540,969 of 21,322,158 eligible arrivals under six minutes, 504,904 major.
  Positive mean uses 2,774,794,352 seconds across 15,256,644 eligible arrivals.
- 19,570,381 of 21,323,722 eligible departures under six minutes, 493,752 major (2.32%).
- National 1,199,775 / 1,307,673. Neutralized 1,232,112 / 1,307,673 (94.22%).
  This is a separate measurement population.
- 676 observed points, no unmatched calls. 1,359 reference points are not
  all commercial stations. The 2026 snapshot cannot prove 2025 geography.
- Missing reported delays A/D 1,105,182 / 1,103,613, including potentially
  inapplicable events. Negative delays 5,894,973 / 3,838,820. No imputation.
  OP1_COD has 768,834 empty fields in the four applicable months.
- Reported versus recomputed discrepancies A/D 6,291,222 / 4,645,386.
  Departure discrepancy share rose from 7.3% in May to 14.9% in June and
  33.2% in July. Cause unknown. Keep reported delay for operational measures.
- 118,697 rows have a later real event date. One earlier departure for
  service June 10, train number 13201, point 37 was planned June 9 at
  23:58:22 and observed 23:59:02 (+40 s). Both dates retained.
  335 rows have real events on January 1, 2026 and 332 have planned ones
  (overlapping sets). No 2026 service or national row.
- March 30 and October 26 service dates have 28,611 and 40,172 observations.
  Respectively 0 and 3 rows contain an hour of 02 in any event clock.
  No absolute 3,600-second delay discrepancy on those service days.
  Local clocks lack offsets. These checks do not resolve repeated hours.

## Build and handoff

One two-thread build ran for 665.74 s (previous 125.45 s on the same dbt
execution metric). 11 successful models including 122.83 s for the observation
fact. 78 passing tests, one warning, no failures or skips. The 39 distinct
staging_delay_without_clock rows reconcile to 17 arrival and 22 departure
events with a delay but incomplete clocks. They remain in the fact.
Dimension link, uniqueness and January/February regression tests passed.

Volume grew from 3,487,225 to 22,427,357 calls (6.43x). Database bytes
grew from 2,917,308,083 to 19,133,724,339. Raw tables including indexes
7,208,747,008 bytes, marts 11,913,420,800, lab unchanged at 2,301,952.
Sampled Python process peak working set 55,222,272 bytes, not a system peak.
During build 644,956,008,448 bytes remained free on C:. Host usage includes
other processes and Docker allocation. Temporary peak not measured.

The reader counted all six tables, lacked write privileges and was denied
raw and lab. `python -m scripts.check_powerbi_import` checked 70 projected
fields with the reader. Expect 366 calendar dates, 13 calendar months,
1,359 points, 436 relations, 12 national rows and 22,427,357 observations.
Only 12 months have service. The extra calendar period supports overnight events.

Static review covered 53 measures and 46 visuals across three pages,
field references, layout bounds and interaction IDs. All month slicers use
Observations > 0. The Executive note explicitly covers Jan–Feb 2025.
No report changes. No annual Desktop execution. After owner approval,
refresh once, clear filters and compare the pooled totals and monthly rows
above. Verify that January 2026 stays out of selectors, inspect daily chart
density and recheck both detail panels. M5 priority cohorts, slot counts and
the approximate 54 s refresh apply only to the earlier import.
