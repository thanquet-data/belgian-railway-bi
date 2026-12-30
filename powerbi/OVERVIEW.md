# Executive Overview | M5-D acceptance

Open Rail.pbip. The existing page uses the registered
[Rail Night theme](Rail.Report/StaticResources/RegisteredResources/RailNight.json).
Keep the theme on future pages. The original Fluent base remains registered.
Desktop saved page 2.2.0, report 3.5.0 and visual container 2.16.0.
Two presentation measures format the existing national and arrival counts
in English for three rate subtitles. Calendar dates use yyyy-MM-dd.
Desktop may still localize axis ticks and numeric separators.

## Desktop checklist

Compare cards in reading order with these [M5-C references](MEASURES.md).
Rates are rounded after division. The fourth card represents positive
eligible arrival delays in minutes.

| Selection | National | Arrival | Major arrival | Mean | Calls | Points |
|---|---:|---:|---:|---:|---:|---:|
| Clear | 90.59% | 90.77% | 2.55% | 3.18 | 3,487,225 | 635 |
| 2025-01 | 91.33% | 91.61% | 2.25% | 3.00 | 1,965,004 | 628 |
| 2025-02 | 89.62% | 89.68% | 2.93% | 3.41 | 1,522,221 | 629 |

1. Check the month dropdown lists all twelve months of 2025 only. Its visual filter
   requires Observations > 0. Months with only national data are therefore
   outside this operational report. No month list is embedded in the filter.
2. Select each month. All six cards and three charts should follow. Expect one
   marker per series and 31 or 28 daily values. Hover for exact rates.
   Clear for both months and 59 days. Check the three subtitle counts against
   National Measurements and Eligible Arrivals in MEASURES.md.
   The official and eligible-call series have different denominators.
3. Check major departure rates against 41040/1869225 and 41499/1444872.
   Select chart marks. Cards and other charts should remain unchanged.
   Use Format > Edit interactions if necessary. Only the slicer should filter.
4. Verify card units, full numeric precision for counts, legends, marker visibility,
   dark surfaces and text clipping at Fit to page. Clear selections before saving.

The fixed note covers [all of 2025](../docs/analysis/2025_PERFORMANCE.md) regardless of slicer selection.
The following evidence refers to the original two-month baseline.
See the [release evidence](../docs/setup/JAN_FEB_RELEASE.md). The reference
snapshot is newer than the service dates. Observed points are distinct recorded
locations. Counts cannot establish service cancellations.

## Checks outside Desktop

Parsed JSON and theme resources locally. Checked 15 projections against TMDL,
27 chart interaction exclusions, 13 unique containers, canvas bounds and all
78 pairs for overlap. Estimated title widths and paragraph heights using
Windows Segoe UI. Recalculated arrival rates from previous SQL counts.
No live Desktop rendering, schema certification or interaction test performed.
