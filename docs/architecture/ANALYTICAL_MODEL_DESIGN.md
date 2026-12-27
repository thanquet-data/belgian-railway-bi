# M4-A | Analytical model proposal

Approved design, 2026-12-27. [Measured grains and keys](../profiling/M4A_ANALYTICAL_AUDIT.md)
and [KPI definitions](../../KPI_DICTIONARY.md) govern the proposal.
[dbt setup](../setup/DBT_PLAN.md) verified. [M4-B/C staging](../setup/DBT_PLAN.md#m4-b-and-m4-c-operations) implemented.

## M4-D implemented views

In analytics_intermediate, stg_historical_calls feeds int_call_events.
Each observation retains both event sides, separate eligibility flags,
signed elapsed seconds and local hour buckets. int_call_context adds a
left join to stg_operational_points on exact text ptcar_no = ptcarid.
Only the selected snapshot enters this join. Its provenance stays separate.
Relation fields pass through unchanged. National reporting stays independent.
See [January checks and proposed measures](../profiling/DELAY_SENSITIVITY.md).
Journey reconstruction remains deferred. Marts remain proposals.

## Business decisions

- A historical observation is one source record at a measurement point.
  It may describe arrival, departure or both. The [monthly dictionary](https://opendata.infrabel.be/explore/dataset/stiptheid-gegevens-maandelijksebestanden/images/?flg=fr-fr)
  identifies DATDEP as departure date, TRAIN_SERV as operator and delays as
  signed seconds. Use DATDEP as service date proxy. Preserve the actual 21 fields.
- A circulation would be one operated train run along an ordered path.
  Neither a number nor an observed date/number group proves this entity.
  Defer journey facts, endpoint inference and cancellation measures.
- A commercial stop requires evidence of scheduled passenger boarding or
  alighting for that service. The [reference](https://opendata.infrabel.be/explore/dataset/operationele-punten-van-het-netwerk/)
  describes operational locations, naming and network classification.
  Coordinates are schematic. Neither commercial names, dwell time nor codes
  prove passenger service. Keep eligibility unknown pending timetable evidence.
- [Official methodology](https://infrabel.be/fr/ponctualite) counts domestic
  destination arrivals and applicable first Brussels North–South junction
  measurements. [National publication](https://opendata.infrabel.be/explore/dataset/nationale-stiptheid-per-maand/?flg=fr-fr)
  distinguishes general and neutralized rates. Do not mix with all-operator
  measurement-point metrics or force equality with 91.33%.

## Power BI constellation

Two facts share a month filter. One-to-many, single-direction relationships
from dimensions to facts. No links between facts, no bidirectional filters.
Use month from dim_month for shared trends. Day, operator, point and relation
filters only affect observations. Label national cards accordingly and disable
misleading interactions. Do not add a second month-to-day path.

```mermaid
erDiagram
    DIM_MONTH ||--o{ FCT_OBSERVATIONS : service_month
    DIM_MONTH ||--o| FCT_NATIONAL_MONTHLY : reporting_month
    DIM_DATE ||--o{ FCT_OBSERVATIONS : service_day
    DIM_POINT ||--o{ FCT_OBSERVATIONS : measured_at
    DIM_RELATION ||--o{ FCT_OBSERVATIONS : service_label
```

| Mart | Grain and key | Attributes, links and acceptance tests |
| --- | --- | --- |
| dim_month | One month, integer YYYYMM | Start, year, month number, sortable label. Unique continuous keys for reporting and service months. January alone is insufficient for trends |
| dim_date | One calendar day, date PK | Gregorian year, month, ISO week/year, weekday and weekend. Span min/max service and all event dates, including Feb 1, no gaps. Mark as date table. Active service date FK, optional inactive event date links later |
| dim_point | One snapshot point, surrogate from capture date and text ptcarid | Dutch/French names, class and codes, lat/lon, reference date. 1,359 unique IDs for this snapshot. Check coordinates, unknowns, no fan-out. Resolve one snapshot explicitly before joining. Never infer historical validity |
| dim_relation | One exact operator, relation, direction tuple, deterministic technical key | Preserve raw labels and separate missing direction state, display unknown without merging labels. 282 tuples. Test key and tuple uniqueness, complete fact coverage and label drift |
| fct_observations | One call, key from batch UUID, part, logical row; keep original triple | Service date/month, point and relation FKs, train number as text, lines and codes, planned/actual arrival and departure timestamps, signed seconds, recalculated seconds, gaps and eligibility flags. No additive rate column. Assert unique triple, 1,965,004 rows, all FKs, counts before/after joins and day by day |
| fct_national_monthly | One national reporting month, month key unique FK | Provenance, reg, tel, regelmaat, separate neutralized and YTD fields, min_rt. One January row. Test counts, 0 to 100 range, month/year agreement, ratio rounding, never sum percentages or YTD |

Use unambiguous length-delimited or JSON array serialization for composite
technical keys, with distinct null and empty markers. Test collision freedom.
Surrogates identify versions, not permanent journeys. Keep high-cardinality
lineage in PostgreSQL for drill-through and exclude it from the default
Power BI import. Use ratio-of-sums measures over eligible records.

No standalone train dimension yet. The same number may represent different
operators, routes and days. Add a train dimension only for stable attributes
and a verified identifier. A future journey fact would require a tested
run ID, trustworthy sequence, split/merge rules, repeated point handling and
coverage checks against independent evidence. Do not count candidate groups
as journeys. For future events use an event ID and a unique event/day bridge
with geography and source provenance. Use existence filters for overlaps.

## Implemented M4-B/C lineage

```mermaid
flowchart LR
    H["raw.active_historical_calls"] --> A["analytics.stg_historical_calls"]
    N["raw.active_national_monthly"] --> B["analytics.stg_national_monthly"]
    P["raw.active_operational_points"] --> C["analytics.stg_operational_points"]
```

All three models are live views. Each retains batch_id, part and row_no.
Only source() references are used. See [field documentation](../../dbt/models/staging/infrabel/staging.yml).
Observation keys serialize the UUID and two positive integers with colons.
They identify source positions within a version, not recurring services.
Date parsing uses an explicit English abbreviation array and make_date.
Clock parsing admits one or two hour digits within 00 to 23. Timestamps
are local wall times without timezone inference. Each event uses its own
date. Blank temporal and numeric fields become SQL NULL. Text codes and
blank labels remain unchanged. No delay imputation or recalculation occurs
in the views. JSON keys are checked before interpretations in later phases.
A reporting month's first day is a month key, not an actual observation day.
Point capture date comes from the approved M3-G mapping. Raw IDs remain text.

## Model contracts and build order

| Proposed dbt model | Grain and key | Content, dependencies and controls |
| --- | --- | --- |
| stg_historical_calls | Same triple as active_historical_calls | Explicit aliases, typed date/time and seconds plus original text. Check nonempty parse failures, preserve zeros/negatives and reconcile daily counts |
| stg_operational_points | Source triple plus snapshot and ptcarid | Extract JSON keys as text and coordinates as numeric. Check presence vs JSON null, unique snapshot/ID, class coverage and ranges |
| stg_national_monthly | Source triple and reporting month | Extract JSON numbers using numeric precision. Check all 11 keys, month, totals and neutralization separately |
| int_call_events | One observation triple | Consume separate actual and planned timestamps already assembled in staging. Handle DDMMMYYYY with explicit month mapping and H:MM:SS. Retain local wall time pending time-zone evidence. Flag rollover, missing components and unexplained deltas. Reconcile M4-A counts |
| int_call_context | One observation triple | Attach one point snapshot and preserve relation fields. Left join and flag unmatched points. Assert no duplicates or losses, keep unknowns visible |

Only the active views expose data to dbt. The project pins operational_points_batch_id and operational_points_snapshot
in [dbt_project.yml](../../dbt/dbt_project.yml). Before enrichment filter
the reference to that exact UUID, then assert one nonempty selected batch,
the approved UUID/date pair and unique nonblank ptcarid within it.
For this release require 1,359 selected records. Build the dimension from
the selected rows only. Left join by text ID and verify row counts and
unique observation triples before and after. Fail on absent or duplicate
matches until reviewed. Never resolve ambiguity with DISTINCT or latest date.
Future releases require an approved month-to-snapshot mapping with exactly
one version per service month. The source and staging checks enforce the selected snapshot. Enrichment and join tests remain future work. Do not derive it from a run date. Keep run approval
metadata in the release record. Never use raw base tables to bypass this limit.
Start staging and intermediate as views. Benchmark the observation mart as
a rebuilt table. Revisit incremental processing only after revision handling
is designed.

## M4 delivery gates

| Phase | Deliverable | Exit criteria |
| --- | --- | --- |
| M4-B | Declare the three active sources, provenance and source tests | Source-only reads via restricted role. 1,965,004 / 1 / 1,359 rows, triple uniqueness and expected approved batches. No freshness failure based on historical service time |
| M4-C | Three typed staging views | Reconcile every source count. No silent parse losses. Test empty, null, signed delay, single-digit hour, 359/360, midnight and Feb 1 fixtures |
| M4-D | Event and context intermediates, journey feasibility decision | Reproduce missing clocks, gaps, four repeated points, 123 inversions and 628 matches. No join multiplication. Record go/no-go for journey analysis |
| M4-E | Calendar, month, point and relation dimensions | Continuous calendar, stable keys, 1,359 points and 282 relation tuples at this release. Review unknowns, historical validity and Power BI filter paths |
| M4-F | Two independent fact marts and measure contracts | Reconcile daily totals, selected denominators, point coverage and official monthly values. Prove station filters cannot alter national observations. No unapproved journey fact |
| M4-G | End-to-end test, documentation and BI handoff | Repeat build on unchanged sources and compare outputs. Run tests and independent SQL, document lineage, exceptions, refresh cost and Power BI acceptance checks. Owner review before M5 |
