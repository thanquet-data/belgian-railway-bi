# M4-D | January 2025 delay sensitivity

## Scope and proposed Power BI contract

Count one observation per source (batch_id, part, row_no), across all operators
and operational point types. Evaluate arrivals and departures independently.
Filter by service_date (DATDEP proxy). A longer service can contribute more rows.
Use the reported series by default to preserve source semantics. Keep elapsed
seconds as a diagnostic because the reasons for differences remain unknown.
Show eligible counts and exclusions alongside each percentage. Return blank
for an empty denominator. Keep official national reporting separate.

For each side, has_plan and has_actual require a date and time together.
Measurable requires both timestamps. Recalculation is impossible otherwise.
Eligible adds a non-null reported delay so both series use identical rows.
Neither a discrepancy nor a negative delay disqualifies an event.

| Mutually exclusive status | Arrival | Departure |
|---|---:|---:|
| eligible | 1,869,060 | 1,869,225 |
| no_event_data (no date, clock or delay) | 95,940 | 95,773 |
| incomplete_timestamps (some evidence, no complete pair) | 4 | 6 |
| missing_reported_delay despite complete pair | 0 | 0 |
| Total excluded from ratios | 95,944 | 95,779 |

All 1,965,004 rows remain. The ten incomplete cases carry a reported value.
The incomplete flag excludes wholly absent sides. Unknowns stay unknown.
Local planned and actual hour buckets cover 00 through 23 independently.
No time zone conversion or peak definition is assumed. Full timestamps keep
355 observations with a February 1 actual event in January service.

## Signed seconds and concordance

Elapsed = actual timestamp minus planned timestamp in seconds.
Gap = reported minus elapsed. A positive gap means the reported value is
higher. Agreement requires zero gap and stays NULL when either input is unknown.

| Gap (s) | Arrivals | Departures |
|---|---:|---:|
| 0 | 1,454,881 | 1,724,165 |
| +1 | 281,182 | 138,059 |
| +50 | 103,963 | 17 |
| +51 | 14,077 | 0 |
| Other nonzero | 14,957 | 6,984 |
| Total divergent | 414,179 | 145,060 |

Arrival gaps of +1, +50 and +51 span all 31 service dates and respectively
574, 305 and 219 points. The +50 group covers 2,647 train numbers and
103,947 rows with THOP1_COD '='. All +51 arrivals have that code.
Both groups occur under SNCB/NMBS. Other arrival gaps range from -2,374
to +109 seconds, including 1,898 cases at +52. Both sides include 688
cases at -10. Departures also include 513 at +80. These associations
cannot establish a cause, rounding rule or correction.

## Sensitivity

Each rate is 100 × qualifying eligible events / eligible events on that side.
Delta is recalculated minus reported in percentage points, before rounding.
Up means crossing from below to at or above the cutoff when recalculating.
Down means the reverse. A single event can cross both cutoffs.

| Side and rule | Reported count (%) | Recalculated count (%) | Delta pp | Up | Down |
|---|---:|---:|---:|---:|---:|
| Arrival <360 | 1,712,336 (91.614822) | 1,713,676 (91.686516) | +0.071694 | 37 | 1,377 |
| Arrival >=900 | 42,052 (2.249901) | 42,021 (2.248242) | -0.001659 | 35 | 66 |
| Departure <360 | 1,715,756 (91.789699) | 1,715,790 (91.791518) | +0.001819 | 21 | 55 |
| Departure >=900 | 41,040 (2.195562) | 41,041 (2.195616) | +0.000053 | 3 | 2 |

At 360 seconds the net gain of 1,340 arrivals hides 1,414 crossings.
The +50 gap accounts for 1,233 downward crossings at 360 and 62 at 900.
The +51 gap contributes 16 and zero respectively. The +1 gap crosses
neither cutoff. Review these groups before changing the reporting basis.

Project bands in signed seconds are early (<0), exact (0), slight (1–359),
significant (360–899) and major (>=900). NULL maps to the missing label
while the numeric value stays NULL. These bands separate early from exact
events and expose six and fifteen minute thresholds for analysis only.
On eligible pairs 56,468 arrivals and 12,401 departures change band.
Rows below are reported bands and columns are recalculated bands.

| Side / reported | Early | Exact | Slight | Significant | Major |
|---|---:|---:|---:|---:|---:|
| Arrival early | 499902 | 25 | 140 | 0 | 0 |
| Arrival exact | 8066 | 10897 | 14 | 0 | 0 |
| Arrival slight | 45928 | 782 | 1146545 | 35 | 2 |
| Arrival significant | 0 | 0 | 1377 | 113262 | 33 |
| Arrival major | 0 | 0 | 0 | 66 | 41986 |
| Departure early | 333852 | 13 | 104 | 1 | 0 |
| Departure exact | 10773 | 16220 | 13 | 0 | 1 |
| Departure slight | 1396 | 22 | 1353342 | 19 | 0 |
| Departure significant | 0 | 0 | 55 | 112372 | 2 |
| Departure major | 0 | 0 | 0 | 2 | 41038 |

## Context and journey decision

Both views preserve 1,965,004 distinct observation keys. Exact text matching
to the selected 2026-12-26 snapshot finds 628 point IDs, zero misses and no
multiplication. Keep the left join and point_matched warning for future misses.
Snapshot labels and schematic coordinates cannot prove January geography or
commercial stops. The [January context](2025_01_HISTORICAL_PROFILE.md)
flag retains 15,502 January 13 records. The alternative service announcement
does not identify individual cancellations.

Within batch, part, service date, operator and train number, 104,054 candidate
groups include 4,049 singletons. All 95,944 absent planned arrival clocks occur
on first file rows and all 95,779 absent planned departure clocks on last rows.
This supports possible origin and terminus non-applicability. File order alone
cannot prove route order. The [prior audit](M4A_ANALYTICAL_AUDIT.md) found
four repeated point cases and 123 backward steps. Defer journey counts until
sequence, repeated visits, splits and merges can be independently validated.

## Reproduction from repository root

~~~powershell
.\.venv-dbt\Scripts\python.exe -B scripts/run_dbt.py run --select path:models/intermediate --no-use-colors
.\.venv-dbt\Scripts\python.exe -B scripts/run_dbt.py test --no-use-colors
~~~

Both views built in 0.30 s. The full suite took 38.76 s in run_results.json.
All 11 additions passed including synthetic boundary and midnight cases.
The prior 48 contributed 47 passes and one staging_delay_without_clock
warning (10 records). Zero errors or skips. January baselines carry the
baseline_2025_01 tag. Keep the permanent grain and formula checks across months.

Run these read-only scripts in railway_bi with the dbt role.

1. [Staging benchmark](../../sql/analysis/m4d_sensitivity.sql) independently subtracts epoch values and uses width_bucket for the matrices and checks group edges (12.35 s).
2. [Context](../../sql/analysis/m4d_context.sql) measures gap concentrations and join coverage (21.07 s). The final query covers all active data, currently January only.
3. [Threshold check](../../sql/analysis/m4d_thresholds.sql) reproduces the matrix totals on the enriched view (8.11 s including client startup). Local timings vary.
