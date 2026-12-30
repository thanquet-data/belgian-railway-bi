# Power BI release audit

## Mission 037 | Annual 2025 import approved

The owner verified the three pages, KPI agreement with SQL and both
interactive panels in Desktop. Refresh took approximately five minutes.
The saved local cache measured 134,883,718 bytes (128.64 MiB).
Individual visual timings remain unmeasured.

The first refresh reported a cyclic reference. At diagnosis, the Power BI
files matched M5 commit 717a2d0 and static review found no explicit cycle.
Replacing navigation with a direct read-only SQL projection of the same
31 observation fields in Power Query and its TMDL partition allowed refresh
to succeed. The original cause remains unconfirmed.

Use [annual.dax](checks/annual.dax) for 2025 and compare with the
[annual SQL references](../docs/setup/ANNUAL_2025.md). This new query
has not itself been executed in Desktop. The other check files explicitly
restrict M5 regression tests to January and February. The March empty case
tests the intersection with that window, not missing annual data.

## M5-G | Original two-month release

29 December 2026 · January and February 2025 service months · local Import

The owner approved all three pages in Desktop, including the time slot panel
and local geographic view. This audit used saved definitions and read-only
PostgreSQL queries. No Desktop session, refresh, rendering or DAX engine run
was performed by the agent. The owner approved M5-G and closed M5.
M6 has not started and requires a separate instruction.

## Reconciliation

[SQL checks](checks/release.sql) ran as railway_bi_reader. Grouping by point
over both months first, then applying at least 10,000 eligible arrivals and
at least 4% major delays on unrounded counts, returns 15 points.
The earlier detailed chat table miscopied KONTICH-LINT [644] as 17,102.
Its actual volume is 15,702 with 776 major delays. Subtracting 1,400 from
274,900 gives **273,500**. The aggregate in NETWORK.md was correct.

| Same 15 points throughout | Eligible | Major |
|---|---:|---:|
| January | 153,816 | 6,599 |
| February | 119,684 | 6,079 |
| Total | 273,500 | 12,678 |

Two methods agree. Window sums use eligible published delays >=900 seconds.
A second query selects the cohort with the major flag and recounts the fact
rows by service month. The pooled share is 4.6355%. Applying thresholds
separately each month selects different populations. These are recorded
events, potentially repeated along a journey. No causal inference.

| SQL reference | January | February | Pooled |
|---|---:|---:|---:|
| Calls | 1,965,004 | 1,522,221 | 3,487,225 |
| Points | 628 | 629 | 635 |
| Arrivals under 360 s / eligible | 1,712,336 / 1,869,060 | 1,295,654 / 1,444,750 | 3,007,990 / 3,313,810 |
| Major arrivals | 42,052 | 42,370 | 84,422 |
| Departures under 360 s / eligible | 1,715,756 / 1,869,225 | 1,298,469 / 1,444,872 | 3,014,225 / 3,314,097 |
| National reg / tel | 105,054 / 115,021 | 80,189 / 89,475 | 185,243 / 204,496 |
| Neutralized numerator | 107,705 | 83,214 | 190,919 |

Divide pooled counts for 90.77% arrivals, 2.55% major arrivals, 90.95%
departures, 90.59% official and 93.36% neutralized. No YTD summation.
SQL also confirmed zero March service calls and no March national row,
58,545 calls at point 220, 192,826 calls with missing direction, 15,502
on January 13 and 43,688 eligible EURST arrivals.

## Saved model and report

Microsoft Tabular loaded six Import tables and five active many-to-one
relationships. Filters flow out of the dimensions. Only month reaches both
facts. All tables, 74 columns and 53 measures have descriptions. All columns
default to no aggregation, 18 are hidden, and coordinate categories match.
The 38 formatted measures comprise 15 counts, 13 rates, six point changes,
two means and two changes in minutes. The remaining 15 are text, colours,
flags or captions. No unresolved measure references in the static scan.

25 measures are referenced directly in PBIR and six more through measures.
The remaining 22 occur in DAX checks, including MoM, quality and neutralized
KPIs. Keep them. Arrival Band Share uses the raw band while Arrival Category
Share clears the ordered label and sort field. They are not interchangeable.
No measured performance benefit from removing fields has been established.

RailNight is registered report-wide. All 46 visual rectangles fit without
overlap. The three pages have 27, 68 and 72 explicit interaction entries
with valid endpoints. The matrix targets four detail cards. Each scatter
and the point ranking target four point cards. Local scatter plots use no
map service. The six queries read local PostgreSQL. The cache is ignored.
Segoe UI estimates fit 43 literal titles/subtitles and seven text boxes.
Actual clipping, dynamic labels and marker overlap require Desktop review.

## Desktop sign-off and timings

The owner ran all three [release.dax](checks/release.dax) blocks successfully
in Power BI Desktop on Windows. The 15 priority points matched SQL at
273,500 eligible arrivals and 12,678 major delays. Reset, Low, Midnight
and Multiple passed, as did the point detail checks.

The owner measured approximately **54 seconds** for a full refresh of the
January–February release. This is a local observation, not a multi-run median.
Individual visual durations in Performance Analyzer remain unmeasured.
This follow-up does not block M5 closure.

### Optional regression and timing protocol

For future releases repeat
[kpis.dax](checks/kpis.dax), [contexts.dax](checks/contexts.dax) and
[filters.dax](checks/filters.dax) for monthly, blank and scope regressions.
Queries simulate filter context. Also check actual interactions:

1. Select each month and clear. Check both facts. March must stay absent.
2. Click Thursday 02 (3/14, 21.43%, low sample) and Monday 00 (123/2,036,
   6.04%). Multi-select and clear should restore the prompt.
3. Click HALLE [504] from both scatters and the ranking (1,115/20,111,
   5.54%). Check point 1689 has no rate. Verify the four KPI cards remain
   stable on panel clicks. Repeat with month and relation slicers.
4. Inspect at Fit to page and 100%, especially long point names, February
   markers and dynamic captions. Reset all selections before saving.

Cache baseline: 25,723,206 bytes (24.53 MiB) in .pbi/cache.abf. This is
neither memory usage nor a model size forecast. With a completed dbt build,
same machine and filters cleared, time Home > Refresh until the progress
dialog closes and cards settle. Record the first run separately and the
median of three warm runs, row counts, date and cache bytes after saving.

For visual timing open View > Performance analyzer, start recording, refresh
visuals and repeat the same month and point selections. Stop and record the
slowest visual per page, DAX query, visual display and Other. Do not sum
overlapping durations. Repeat before optimizing.
[Microsoft guide](https://learn.microsoft.com/en-us/power-bi/create-reports/performance-analyzer).

## Midnight diagnostic correction

Monday contains 2,036 calls at numeric hour zero (all eligible, 123 major)
and 22,859 calls with no planned hour (none eligible), verified in reader SQL.
The original diagnostic used DAX loose equality (= 0), matching both zero
and BLANK(). That filter fails HASONEFILTER on the hour and SELECTEDVALUE
returns blank for multiple values. The panel correctly requested one slot.
Strict equality (== 0) selects midnight alone. ISBLANK(0) is false.
Only the query changed. Measures and visual interactions remain untouched.
Desktop confirmed Monday 00:00 with 123 major delays among 2,036 eligible
arrivals (6.04%).

## Before extending

No fixed year in measure expressions or month selectors. The slicers use
Observations > 0. New months require approved active batches, completed dbt
builds, matching schemas and an Import refresh. Check calendar continuity,
overnight events, DST, new bands, one national row per month, snapshot
coverage and the preceding calendar month. The January 13 flag is historical.
Retain the explicitly dated Jan–Feb note or update it with fresh evidence.
Review the December 2026 snapshot caveat and scatter bounds on replacement.
Retain the 1,000-call screen but review its selectivity and the 10,000/4%
screen as exposure grows. Recheck daily chart density and year boundaries.

At the same daily volume 365 days would mean about 21.6 million calls.
This is a scenario only. Measure after each expansion before considering
column pruning, preaggregation or refresh changes. No future month was tested.
