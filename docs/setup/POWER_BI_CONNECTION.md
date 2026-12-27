# Power BI Desktop | Local connection plan

## Refresh gate

Pause refresh before dbt build. The six tables are replaced in separate
transactions. A failed or running build can expose mixed generations even
when every SELECT works. Keep the last validated import until the full build,
SQL checks and reader checks succeed. Review warnings, fix failures and
rerun the build against frozen active batches before refreshing.

## Connection

Use the PostgreSQL connector with server `127.0.0.1:5432`, database
`railway_bi`, database credentials and login `railway_bi_reader`.
Enter the password from local ignored `.env.reader` only in the credential
dialog. Keep it out of queries, Git, screenshots and reports.

Run `.\.venv\Scripts\python.exe -B -m scripts.bi_reader --create` once
after approval on a new installation. On this installation omit --create.
The script grants usage and SELECT on current marts plus default SELECT
for future tables created by railway_dbt in analytics_marts. Reserve that
schema for BI content. A different creator requires its own grants.
Default PostgreSQL PUBLIC privileges such as temporary objects and system
catalog visibility are outside this application-table restriction.

Prefer **Import** for this local MVP. Visual interaction then works on a
validated snapshot even with Docker stopped. DirectQuery would depend on
PostgreSQL availability and query latency for each interaction and could
see partial rebuilds. Reconsider after measuring annual refresh, model size
and memory with a narrow import. No Power BI benchmark has been run.

## Import only analytics_marts

| Table | Initial columns |
|---|---|
| dim_month | month_key, month_start, month_label, year, quarter, month |
| dim_date | calendar_date, year, quarter, month, isoyear, week, isodow, is_weekend |
| dim_point | point_key, ptcarid, longnamefrench, longnamedutch, class_fr, class_en, latitude, longitude, snapshot_date |
| dim_relation | relation_key, train_serv, relation, relation_direction, direction_missing |
| fct_observations | month_key, service_date, point_key, relation_key, point_matched, train_no, is_jan13_alternative_service_day, planned_date_arr/dep, real_date_arr/dep, delay_arr, delay_dep and the event fields below |
| fct_national_monthly | month_key, reporting_month, reg, tel, min_rt, regelmaat, reg_neutr, regelmaatneutralisatie, reg_ytd, tel_ytd, regelmaat_ytd |

For both arrival_ and departure_ include eligible, status, under_six_minutes,
major, reported_band, agrees, gap_seconds, planned_hour and actual_hour.
Add recalculated_seconds only for diagnostics. Keep high-cardinality
observation_key, timestamps, geometry and batch provenance in PostgreSQL
unless drill-through requires them. Use row count at the tested fact grain.
Keep codes as text. Sort month_label by month_key. Disable automatic date tables.

## Relationships

Configure single-direction 1:* from each dimension to its fact, including
the monthly national link despite its unique month. Check auto-detected links.

~~~mermaid
flowchart LR
 M[dim_month] -->|month_key| O[fct_observations]
 M -->|month_key| N[fct_national_monthly]
 D[dim_date] -->|calendar_date to service_date| O
 P[dim_point] -->|point_key| O
 R[dim_relation] -->|relation_key| O
~~~

Use dim_month for shared filters. No fact-to-fact or month-to-day link.
The active daily role is service date. Keep the four planned and actual
date links inactive for explicit event measures. February 1 events may belong
to January or February service. March 1 events here belong to February.
Extend to full years before relying on classic time
intelligence. Test that point, day and relation filters leave national values
unchanged and that March has a blank national card.

## Future DAX acceptance

Use the [measure mapping](../../KPI_DICTIONARY.md) for formulas and the
[two-month release](JAN_FEB_RELEASE.md) for acceptance results. Expect
3,487,225 observations with no filter and 1,522,221 for February alone.
For both months, check 90.7713% under six minutes at arrival and a 90.59%
national ratio. Use sums of eligible counts for the first, sums of reg and
tel for the second. February alone must show 89.62% monthly and 90.59% YTD.
For January alone, verify the following original controls.
Count TRUE flags over eligible rows with DIVIDE and return blank for zero
denominators. NULL flags are exclusions. Count 1,965,004 observations.
Arrivals under six minutes and major are 1,712,336 and 42,052 over 1,869,060.
Departures are 1,715,756 and 41,040 over 1,869,225. Average positive eligible
arrival seconds divided by 60 rounds to 3.00 minutes. Count 414,179 arrival
mismatches. Use SELECTEDVALUE on one official month and divide published
percentages by 100 for percentage formatting. Expect 91.33% (105,054 of
115,021) and 93.64% neutralized (107,705). Never sum YTD or percentages.
National methodology differs from call weighting. No journey or cancellation
inference. The 2026-12-26 snapshot has schematic coordinates and uncertain
historical validity. Operational points can lack commercial service.
