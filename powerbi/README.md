# Power BI | Rail.pbip

[Annual import approved](VALIDATION.md) after the owner verified all three pages.
The full 2025 refresh took about five minutes. The earlier 54-second
measurement covered January and February only.
Performance Analyzer timings by visual remain unmeasured.

## M5-B | Semantic model

Close Desktop before external edits. Reopen Rail.pbip with PostgreSQL running
and refresh dim_date to populate weekday_name in English. The model now has
70 imported fields, one Power Query weekday label and three calculated columns.
No source rows are filtered. See the [M5 release audit](VALIDATION.md).
Check Model view for five active, single-direction relationships from the
unique dimension side to the many side, including the national fact to keep
filtering one-way even though it currently contains one row per reported month.

| One | Many |
|---|---|
| dim_month.month_key | fct_observations.month_key |
| dim_month.month_key | fct_national_monthly.month_key |
| dim_date.calendar_date | fct_observations.service_date |
| dim_point.point_key | fct_observations.point_key |
| dim_relation.relation_key | fct_observations.relation_key |

Use dim_month for shared filters. No date-to-month or fact-to-fact links.
The date table uses calendar_date (366 continuous dates from January 1, 2025
through January 1, 2026). Overnight events do not change service date. Check month_label
sorted by month_key and weekday_name by isodow (Monday first). Hidden keys
and diagnostic fields remain available for calculations. All columns default
to no summarization to prevent accidental totals, especially of percentages.
Latitude and Longitude categories describe operational points from a later
snapshot and do not establish commercial stops or historical accuracy.

Microsoft Tabular deserialization verified the model metadata offline.
Run [annual.dax](checks/annual.dax) for the full year. The following
[filters.dax](checks/filters.dax) regression scenarios cover January–February only.
Use [release.dax](checks/release.dax) for the original two-month cohorts.
The query tab saved in the project predates the explicit month filters.
The owner confirmed all seven scenarios in Desktop. Continue with
[M5-C measure checks](MEASURES.md).

| Scenario | Calls | National |
|---|---:|---:|
| All | 3487225 | 2 |
| January | 1965004 | 1 |
| February | 1522221 | 1 |
| March | 0 | 0 |
| January 13 | 15502 | 2 |
| Bruxelles-Midi (220) | 58545 | 2 |
| Missing direction | 192826 | 2 |

Calls count observations, not journeys. National counts published monthly rows.
Close the diagnostic tab and save after verification.

## M5-A | First Desktop import

Desktop generated Rail.pbip, Rail.Report and Rail.SemanticModel. The six
Power Query M source snippets do not contain credentials. Each reads a
single PostgreSQL table, keeps an explicit column list and assigns types.
No filtering, joins, deduplication, replacement of nulls or KPI calculations.

## Local checks and limits

Power BI Desktop Store package 2.161.851.0 x64 detected on Windows 11 Home
10.0.26300 x64. Ryzen 7 7800X3D, 31.07 GiB visible RAM, 7.08 GiB available
at check time, about 628 GiB free on C, 2560 × 1440 reported, .NET Framework
release 534296, WebView2 159.0.4402.78 and WMI running. Local prerequisites
look adequate. The owner reported a successful, fast first import. The saved
TMDL uses six M queries and 70 fields in Import mode. The report uses
short table names without the analytics_marts prefix. The observation
partition now selects its fields with direct SQL. Query folding and
per-visual timings were not independently measured.

The two commands below run from the repository root. The first without
--create only checks the existing reader. The second extracts the declared
field lists and checks their PostgreSQL types and row counts under read-only
transactions. It uses no admin credentials and does not run the M engine.

~~~powershell
.\.venv\Scripts\python.exe -B -m scripts.bi_reader
.\.venv\Scripts\python.exe -B -m scripts.check_powerbi_import
~~~

Both succeeded against PostgreSQL 17.12. All six tables were readable,
write rights absent, raw and lab denied. Point and relation keys remain
distinct under lowercasing (1,359 and 286). Local listener 127.0.0.1:5432
only, server SSL off. Use this setup only on the same machine.

## First import

1. Start a blank Power BI Desktop report. Under File > Options and settings
   > Options > Current file > Data Load, disable automatic date/time,
   first-load relationship import and automatic relationship detection.
   Leave global defaults unchanged. Relationships and DAX belong to later steps.
2. Get data > PostgreSQL database. Use 127.0.0.1:5432, database railway_bi,
   Import. Leave native SQL blank. Choose Database authentication and
   railway_bi_reader. Enter only the value after the first equals sign in the
   ignored .env.reader file. Never paste credentials into M or Git. If saved
   credentials use another identity, edit permissions for this source first.
   Check the loopback address before accepting a local unencrypted connection.
3. In Navigator select only the six analytics_marts tables below. Choose
   Transform Data. For each query, open Advanced Editor, replace the entire
   expression with its matching .pq file contents and confirm. Use the
   unqualified table name as query name. Do not import .pq files as data.
   Alternatively create six blank queries with these expressions.
4. Verify each preview and the final Typed step. A preview may be partial.
   Keep the six loads enabled. Close & Apply once. Check totals in Table view
   with filters cleared. Do not remove duplicates even when two rows look
   identical after projection.
5. Save As > Power BI Project (*.pbip) in this folder with short name Rail.
   Keep the sibling Rail.Report and Rail.SemanticModel folders together.
   If the format is unavailable, check the project save option under preview
   features if present and restart if required. Do not rename a PBIX file.
   Review the Git diff for literal values and secrets before staging files.

| Table | Columns kept / available | Expected rows |
|---|---:|---:|
| dim_month | 6 / 6 | 13 |
| dim_date | 8 / 8 | 366 |
| dim_point | 9 / 24 | 1,359 |
| dim_relation | 5 / 5 | 436 |
| fct_national_monthly | 11 / 15 | 12 |
| fct_observations | 31 / 56 | 22,427,357 |

## Projection and types

### [dim_month](queries/dim_month.pq)

- **Whole number** — `month_key`, `year`, `quarter`, `month`
- **Date** — `month_start`
- **Text** — `month_label`

### [dim_date](queries/dim_date.pq)

- **Date** — `calendar_date`
- **Whole number** — `year`, `quarter`, `month`, `isoyear`, `week`, `isodow`
- **True/False** — `is_weekend`

### [dim_point](queries/dim_point.pq)

- **Text** — `point_key`, `ptcarid`, `longnamefrench`, `longnamedutch`, `class_fr`, `class_en`
- **Decimal number** — `latitude`, `longitude`
- **Date** — `snapshot_date`

### [dim_relation](queries/dim_relation.pq)

- **Text** — `relation_key`, `train_serv`, `relation`, `relation_direction`
- **True/False** — `direction_missing`

### [fct_national_monthly](queries/fct_national_monthly.pq)

- **Whole number** — `month_key`, `reg`, `tel`, `reg_neutr`, `min_rt`, `reg_ytd`, `tel_ytd`
- **Date** — `reporting_month`
- **Decimal number** — `regelmaat`, `regelmaatneutralisatie`, `regelmaat_ytd`

### [fct_observations](queries/fct_observations.pq)

- **Whole number** — `month_key`, `delay_arr`, `delay_dep`, `arrival_planned_hour`, `departure_planned_hour`, `arrival_actual_hour`, `departure_actual_hour`, `arrival_gap_seconds`, `departure_gap_seconds`
- **Date** — `service_date`, `planned_date_arr`, `planned_date_dep`, `real_date_arr`, `real_date_dep`
- **Text** — `point_key`, `relation_key`, `train_no`, `arrival_status`, `departure_status`, `arrival_reported_band`, `departure_reported_band`
- **True/False** — `point_matched`, `is_jan13_alternative_service_day`, `arrival_eligible`, `departure_eligible`, `arrival_agrees`, `departure_agrees`, `arrival_under_six_minutes`, `departure_under_six_minutes`, `arrival_major`, `departure_major`

## Why 70 of 114 columns

- Keep all calendar and relation attributes. Codes and dimension keys remain
  text, including leading zeros. month_key is an integer on both sides.
- Points retain French and Dutch names, two classification labels, schematic
  coordinates and capture date. Omit geometry JSON, alternate names,
  technical lineage, redundant classifications and secondary codes.
- Omit national provenance and reporting_year because dim_month supplies
  the year. Keep monthly and cumulative counts separate. Source percentages
  are already on a 0–100 scale. Use Decimal number without rounding.
- The largest savings should come from omitting observation_key, batch and
  row lineage, precise timestamps and clocks. Use row count at the tested
  grain. Keep event dates and hours for overnight and time-of-day analysis.
  Keep published delay, signed gap, status and comparison flags. Detailed
  recalculation fields, diagnostic codes and line identifiers stay in dbt.
  The January context flag is specific to one date. It cannot represent
  February's alternative timetable. See the [February context](../docs/profiling/2025_02_HISTORICAL_PROFILE.md).
- Import snapshots the validated release. Refresh only after a complete dbt
  build. No Desktop memory or model size estimate follows from SQL storage.

[Microsoft prerequisites](https://learn.microsoft.com/fr-fr/power-bi/fundamentals/desktop-get-the-desktop),
[PostgreSQL connector](https://learn.microsoft.com/fr-fr/power-query/connectors/postgresql),
[PBIP](https://learn.microsoft.com/fr-fr/power-bi/developer/projects/projects-overview)
and [automatic relationships](https://learn.microsoft.com/fr-fr/power-bi/transform-model/desktop-create-and-manage-relationships).
