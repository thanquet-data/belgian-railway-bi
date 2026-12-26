# Local sample dictionary — M1-D

Scope: [three JSON responses](SAMPLE_MANIFEST.md) captured on 2026-12-26. Run
`.\.venv\Scripts\python.exe analysis\inspect_samples.py` from the repository root.
The script reads local files only. API types and business labels come from the
[previously checked Infrabel schemas and descriptions](../../DATA_SOURCES.md).
Name variants and language suffixes are interpreted from field names.
Formats illustrate observed values, without imposing validation rules.

## Response structure

Each root object becomes a Python dictionary. `total_count` (integer) counts API
matches before pagination. `results` is a list of record dictionaries.
Field counts exclude the envelope and nested keys.

| Source | API matches | Saved records | Fields |
| --- | ---: | ---: | ---: |
| Daily | 48,211 | 100 | 18 |
| National, filtered to January 2025 | 1 | 1 | 11 |
| Operational points | 1,359 | 50 | 18 |

The earlier daily catalogue count (70,028) came from a separate metadata check.
The archived response is authoritative for this request. The reason for the difference is unknown.

Observed types cover all values present under each key. JSON strings become
`str`, numbers here become `int` or `float`, objects become `dict` and explicit
`null` becomes `NoneType`. An absent key contributes no type. These observations
cannot establish required fields or uniqueness. Text and identifiers have no measurement unit.

## Daily J-1 — passenger train observations at stops

All departure dates are 2026-12-25 (Christmas Day). The first page may reflect
holiday operations. Keep event dates separate from the departure date. No time
zone or midnight convention was inferred. Negative delays indicate early events.
Missing arrivals do not establish cancellation or zero delay.

| Field | API | Python observed | Meaning and unit | Historical description |
| --- | --- | --- | --- | --- |
| `datdep` | date | str | Departure date (YYYY-MM-DD) | `DATDEP` |
| `train_no` | text | str | Train number (identifier) | `TRAIN_NO` |
| `relation` | text | str | Service relation | `RELATION` |
| `train_serv` | text | str | Railway operator | `TRAIN_SERV` |
| `line_no_dep` | text | str, NoneType | Departure line identifier | `LINE_NO_DEP` |
| `real_time_arr` | text | str, NoneType | Actual arrival time (HH:MM:SS) | `REAL_TIME_ARR` |
| `real_time_dep` | text | str, NoneType | Actual departure time (HH:MM:SS) | `REAL_TIME_DEP` |
| `planned_time_arr` | text | str, NoneType | Scheduled arrival time (HH:MM:SS) | `PLANNED_TIME_ARR` |
| `planned_time_dep` | text | str, NoneType | Scheduled departure time (HH:MM:SS) | `PLANNED_TIME_DEP` |
| `delay_arr` | int | int, NoneType | Signed arrival delay (seconds) | `DELAY_ARR` |
| `delay_dep` | int | int, NoneType | Signed departure delay (seconds) | `DELAY_DEP` |
| `relation_direction` | text | str | Direction of the service relation | `RELATION_DIRECTION` |
| `ptcar_lg_nm_nl` | text | str | Stop name as supplied | `PTCAR_LG_NM_NL` |
| `line_no_arr` | text | str, NoneType | Arrival line identifier | `LINE_NO_ARR` |
| `planned_date_arr` | date | str, NoneType | Scheduled arrival date | `PLANNED_DATE_ARR` |
| `planned_date_dep` | date | str, NoneType | Scheduled departure date | `PLANNED_DATE_DEP` |
| `real_date_arr` | date | str, NoneType | Actual arrival date | `REAL_DATE_ARR` |
| `real_date_dep` | date | str, NoneType | Actual departure date | `REAL_DATE_DEP` |

### Historical comparison

All 18 local names match documented historical names after case normalization.
The 19th documented CSV field, `PTCAR_NO` (measurement point number), is absent
from every local daily record. This is different from a key with a null value.
The stop name does not establish a link to `ptcarid`. The file catalogue itself
contains only `mois` and `link_to_data`. The January CSV was never opened.
Its header, physical types, field order and actual identifier coverage remain unknown.

## National monthly — one published domestic aggregate

| Field | API | Python observed | Meaning and unit |
| --- | --- | --- | --- |
| `jaar` | date | str | Reporting year (YYYY) |
| `maand` | date | str | Reporting month (YYYY-MM) |
| `regelmaat` | double | float | Published punctuality (%) |
| `tel` | int | int | Train measurements (count) |
| `reg` | int | int | Measurements under six minutes late (count) |
| `min_rt` | int | int | Delay minutes |
| `regelmaatneutralisatie` | double | float | Punctuality after neutralization (%) |
| `reg_neutr` | int | int | Measurements under six minutes late after neutralization (count) |
| `tel_ytd` | int | int | Year-to-date measurements (count) |
| `reg_ytd` | int | int | Year-to-date measurements under six minutes late (count) |
| `regelmaat_ytd` | double | float | Year-to-date punctuality (%) |

Measure at the terminus and, where applicable, the first Brussels North–South
junction station encountered. Counts refer to measurements. Keep neutralized,
ordinary and cumulative series separate. This period cannot be compared directly
with the daily sample.

## Operational points — reference snapshot

| Field | API | Python observed | Meaning and unit |
| --- | --- | --- | --- |
| `geo_point_2d` | geo_point_2d | dict | Point location (longitude and latitude) |
| `geo_shape` | geo_shape | dict | Geometry feature |
| `ptcarid` | text | str | Operational point identifier |
| `taftapcode` | text | str | TAF/TAP code |
| `symbolicname` | text | str | Symbolic name |
| `shortnamefrench` | text | str | Short French name |
| `shortnamedutch` | text | str | Short Dutch name |
| `longnamefrench` | text | str | Long French name |
| `longnamedutch` | text | str | Long Dutch name |
| `commercialshortnamefrench` | text | str | Short French commercial name |
| `commercialshortnamedutch` | text | str | Short Dutch commercial name |
| `commercialmiddlenamefrench` | text | str | Medium French commercial name |
| `commercialmiddlenamedutch` | text | str | Medium Dutch commercial name |
| `commerciallongnamefrench` | text | str | Long French commercial name |
| `commerciallongnamedutch` | text | str | Long Dutch commercial name |
| `classification` | text | str | Point classification (language unconfirmed) |
| `class_en` | text | str | English classification label |
| `class_fr` | text | str | French classification label |

The first record illustrates nested objects: `geo_point_2d.lon` and
`geo_point_2d.lat` are floats. `geo_shape` contains `type` (Feature),
`geometry` (Point with a two-number coordinates list) and `properties` (object).
Coordinate values appear consistent with decimal degrees. Units and reference
system remain unconfirmed. Locations are schematic. Historical validity and
matching to stop observations have not been tested.
