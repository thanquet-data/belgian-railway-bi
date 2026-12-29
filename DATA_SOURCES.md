# Infrabel source register — M1 discovery and M3-D contracts

The [February 2025 preflight](docs/setup/MULTI_MONTH.md) records the
2026-12-27 catalogue and HEAD checks. Historical CSV announced at
254,626,998 bytes and monthly JSON at 285 bytes. Both sizes confirmed during
[February acquisition](docs/profiling/2025_02_HISTORICAL_PROFILE.md).

See the [historical review](docs/profiling/HISTORICAL_SCHEMA.md) and
[field contracts](ingestion/readers.py). The January prefix contains 21 fields, including THOP1_COD and CIRC_TYP beyond the 19 documented names. Full-month conformance remains provisional. The M1 point snapshot is checked in numeric ID order with
text IDs preserved. Do not backdate the reference. Live J-1 remains in M6.

Checked 2026-12-26 (Europe/Brussels). Inventory counts below are API snapshots from M1-A/B. See the [manifest](docs/profiling/SAMPLE_MANIFEST.md) for subsequent local acquisitions.

## Verified inventory

All four Infrabel dataset pages returned HTTP 200. Publisher names come from the portal. Frequency is declared, and the date is the UTC `data_processed` field, not the service date or a freshness guarantee.

| Dataset and official page | Infrabel publisher | Frequency | Processed | API records | Schema |
| --- | --- | --- | --- | ---: | --- |
| [Monthly file catalogue](https://opendata.infrabel.be/explore/dataset/stiptheid-gegevens-maandelijksebestanden/) | Traffic Management and Services | Monthly | 2026-12-10 | 155 file references | [2 fields](https://opendata.infrabel.be/api/explore/v2.1/catalog/datasets/stiptheid-gegevens-maandelijksebestanden) |
| [National punctuality](https://opendata.infrabel.be/explore/dataset/nationale-stiptheid-per-maand/) | Traffic Management and Services | Monthly | 2026-12-10 | 131 aggregate records | [11 fields](https://opendata.infrabel.be/api/explore/v2.1/catalog/datasets/nationale-stiptheid-per-maand) |
| [Operational points](https://opendata.infrabel.be/explore/dataset/operationele-punten-van-het-netwerk/) | Assets Management | Quarterly | 2026-06-15 | 1,359 points | [18 fields](https://opendata.infrabel.be/api/explore/v2.1/catalog/datasets/operationele-punten-van-het-netwerk) |
| [Daily J-1](https://opendata.infrabel.be/explore/dataset/ruwe-gegevens-van-stiptheid-d-1/) | Traffic Management and Services | Daily replacement | 2026-12-25 | 70,028 records | [18 fields](https://opendata.infrabel.be/api/explore/v2.1/catalog/datasets/ruwe-gegevens-van-stiptheid-d-1) |

### Rights and access

All four metadata entries specify [Infrabel CC0 Universal](https://infrabel.opendatasoft.com/pages/license/). [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) permits copying, modification and redistribution, including commercial reuse, without mandatory attribution. Cite Infrabel, dataset, URL and retrieval date for traceability. Avoid implying endorsement. Other rights and API limits are separate. Keep raw files outside Git.

The schema links above are public [Explore API v2.1](https://help.opendatasoft.com/apis/ods-explore-v2/) endpoints. Anonymous requests worked without a key. Append `/records?limit=0` for counts (tested on all four), or `/exports` for format discovery. All advertised CSV, JSON, JSONL, XLSX and Parquet among others. Points also offer GeoJSON, KML and SHP. No export was requested. Full export sizes and portal-specific quotas remain unknown. Use `where` to filter, `select` to project columns and `limit` to bound rows. Row limits do not bound bytes.

## January 2025 and documented schemas

### Historical raw punctuality

The catalogue contains only `mois` (date) and `link_to_data` (text). Sorting by month returned endpoints 2014-01 and 2026-11. The French description says 2019, the Dutch one 2014. Endpoint dates alone cannot establish continuity.

[January catalogue lookup](https://opendata.infrabel.be/api/explore/v2.1/catalog/datasets/stiptheid-gegevens-maandelijksebestanden/records?where=mois%3Ddate%272025-01-01%27&limit=1) returned one [January CSV link](https://fr.ftp.opendatasoft.com/infrabel/PunctualityHistory/Data_raw_punctuality_202501.csv). HTTP HEAD returned 200, `application/octet-stream`, 329,488,802 bytes (314.23 MiB) and `Accept-Ranges: bytes`. M1 fetched no body. M3-D subsequently verified HTTP 206 for bytes 0?1048575 on 2026-12-26. Catalogue filters select files only. No direct historical stop-level filter identified here. The prefix confirms a comma-separated header. Full encoding, total rows, coverage of all 31 service dates and completeness remain unverified.

The file description lists 19 fields for domestic and international passenger train calls. Preserve identifiers as text for literal comparison.

- Departure date and service details — `DATDEP`, `TRAIN_NO`, `RELATION`, `TRAIN_SERV`, `RELATION_DIRECTION`.
- Measurement point and lines — `PTCAR_NO`, `PTCAR_LG_NM_NL`, `LINE_NO_ARR`, `LINE_NO_DEP`.
- Planned and actual events — `PLANNED_DATE_ARR`, `PLANNED_TIME_ARR`, `REAL_DATE_ARR`, `REAL_TIME_ARR` and corresponding departure fields ending in `_DEP`.
- Signed seconds — `DELAY_ARR`, `DELAY_DEP`. Negative values indicate early events.

### National monthly punctuality

[January count only](https://opendata.infrabel.be/api/explore/v2.1/catalog/datasets/nationale-stiptheid-per-maand/records?where=maand%3Ddate%272025-01-01%27&limit=0) returned one match. Dates are `jaar` and `maand`. Use published `regelmaat` (%) for the unneutralized measure. Check `reg` (under six minutes) against `tel` (measurements) and inspect `min_rt` (delay minutes). Keep `regelmaatneutralisatie`, `reg_neutr` and cumulative `tel_ytd`, `reg_ytd`, `regelmaat_ytd` separate.

[Official methodology](https://infrabel.be/fr/ponctualite) counts domestic arrivals at the terminus and, where applicable, the first Brussels North–South junction station encountered. Punctual means less than six minutes late. Measurements can exceed journeys. Never multiply monthly values across stops or compare all observed stops directly with this percentage.

### Operational points

Use the direct Infrabel publication above instead of the Mons catalogue. Fields include text `ptcarid`, `taftapcode`, `symbolicname`, French and Dutch names, classification and geographic fields `geo_point_2d` and `geo_shape`. Coordinates are schematic. Current metadata does not establish January 2025 validity. Test uniqueness and coverage before relating `PTCAR_NO` to `ptcarid`. Avoid name-only joins.

### Daily fallback

Each morning replaces the previous snapshot. Check actual `datdep` at acquisition. The Dutch description covers trains that ran and explains absent origin arrivals and terminal departures. Never infer cancellation or zero delay from missing values.

Despite the catalogue's equivalence claim, the daily API lists lowercase counterparts of the historical fields **except PTCAR_NO**. Dates are date fields, times and identifiers text, delays integers. This supports introductory profiling but cannot validate the historical point key, January coverage or monthly KPIs.

## Acquired in M1-C and M1-F

- J-1: first 100 records of 48,211 API matches, all dated 2026-12-25. The earlier metadata count of 70,028 differs for an unknown reason. The response lacks PTCAR_NO.
- National: one January 2025 record. Its published rate agrees with the measurement counts.
- Points: a first page of 50 followed by 14 separate pages covering all 1,359 IDs. The 50 are already included. Exact name candidates are exploratory.
- All transfers stayed within the 5 MiB per-source budget. The historical CSV remains unexamined. See the [M1 review](docs/profiling/M1_SUMMARY.md) for scope and open questions.

## Deferred sources (not checked in this block)

| Source | URL | Limitation |
| --- | --- | --- |
| Infrabel monthly loss-of-punctuality causes | https://opendata.infrabel.be/explore/dataset/oorzaken-vertraging-per-maand/ | Aggregate scores/categories of responsibility; not individual causes |
| Infrabel monthly cancellations | https://opendata.infrabel.be/explore/dataset/maandelijks-afgeschafte-treinen-per-operator/ | Monthly counts by operator/type, with definitions that must be checked before combining old/new series |

## 2025 historical contract update
January–August files have 21 fields. September–December have 22, including
OP1_COD in addition to THOP1_COD. No assumption for future periods.
See [annual evidence](docs/setup/ANNUAL_2025.md).
