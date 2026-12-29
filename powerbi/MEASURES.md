# M5-C | Measure acceptance

M5-B was confirmed in Desktop by the owner. M5-C has SQL references and
static metadata checks only. Reopen Rail.pbip. In DAX query view run
[monthly and total checks](checks/kpis.dax) and [filter checks](checks/contexts.dax).
Each EVALUATE produces a separate grid. Rates are fractions before formatting.
Compare unrounded values, allowing for floating point precision.

## Independent references

[Read-only SQL](checks/kpis.sql) executed as railway_bi_reader on the
January and February 2025 release. Each side below lists eligible calls,
under 360 seconds, at least 900 seconds, mean positive minutes and mismatches.

| Metric | January | February | All |
|---|---:|---:|---:|
| Calls | 1965004 | 1522221 | 3487225 |
| Service days | 31 | 28 | 59 |
| Observed points | 628 | 629 | 635 |
| Arrival | 1869060 / 1712336 / 42052 / 2.997237 / 414179 | 1444750 / 1295654 / 42370 / 3.410861 / 309221 | 3313810 / 3007990 / 84422 / 3.179167 / 723400 |
| Departure | 1869225 / 1715756 / 41040 / 2.657166 / 145060 | 1444872 / 1298469 / 41499 / 3.049427 / 111222 | 3314097 / 3014225 / 82539 / 2.828981 / 256282 |
| Incomplete calls | 10 | 11 | 21 |
| Unmatched calls | 0 | 0 | 0 |
| National measurements | 115021 | 89475 | 204496 |
| General numerator | 105054 | 80189 | 185243 |
| Neutralized numerator | 107705 | 83214 | 190919 |

Divide threshold and mismatch counts by eligible calls on the same side.
Coverage uses all calls. Strict FALSE excludes missing comparisons. A zero
count requires observed calls. No calls or no denominator gives blank.
Group Observations by each reported band separately. Shares including missing
should sum to 100% per populated month. Bands retain ineligible observations.

Use dim_month for comparisons. February changes from January are -442783
calls, -1.93467 and -1.92229 percentage points for arrivals and departures
under six minutes, +0.413624 minutes for positive arrivals and -1.71294
points nationally. January, March and grand total changes must be blank.
Only month filters are replaced for the preceding month. Point and relation
filters persist. Direct service day or dim_date filters suppress operational
changes. Use whole released months only. The model cannot certify completeness
of future releases. National changes ignore operational filters.

Point 220, missing direction and January 13 should return 58545, 192826 and
15502 calls respectively with 204496 national measurements each. February day
and conflicting January day within February both keep 89475 national measures
and the February national change. Operational change stays blank. Conflicting
dates yield blank calls and rate. March has no calls or official measures.
Never sum YTD snapshots. See [KPI definitions](../KPI_DICTIONARY.md).
