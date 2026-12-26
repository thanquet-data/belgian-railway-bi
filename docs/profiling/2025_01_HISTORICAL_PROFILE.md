# January 2025 | M3-F historical acceptance report

**Published in M3-G.** See the [approval and replay record](../setup/M3_OPERATIONS.md). On 2026-12-27 Brussels
time the pipeline inserted 1,965,004 call observations in railway_bi.raw.
All three versions were inactive at the M3-F checkpoint. No observed row was repaired or removed.

## Evidence and budget

[Infrabel source register](../../DATA_SOURCES.md), CC0 1.0.
The [January file](https://fr.ftp.opendatasoft.com/infrabel/PunctualityHistory/Data_raw_punctuality_202501.csv)
was retrieved from 2026-12-26 23:16:39 to 23:17:23 UTC. Each HTTP 200 response
took one attempt. Counters measure body bytes across attempts, excluding TLS
and headers. Local manifests and reports are named by run ID under
data/ingestion/manifests and data/ingestion/reports.

| Acquisition run ID | Bytes | Cap | Seconds |
| --- | ---: | ---: | ---: |
| Catalogue c27c5f418fd64e82b6a6724569155038 | 163 | 5 MiB | 0.764 |
| CSV 7fae6aa4bd7c4c0b8eaeb6408326c3b6 | 329,488,802 | 700 MiB | 44.606 |

Total 329,488,965 bytes. CSV length equals HEAD and GET Content-Length.
SHA-256 `0b37c7f77067c78353550574d9b1984e89d00bc95dcc740315ec561a11e6fd7d`.
The first 1,048,576 bytes equal the [M3-D prefix](HISTORICAL_SCHEMA.md)
byte for byte after rechecking its digest. The prefix was never appended.
The complete file decoded as UTF-8 without BOM and used the same 21 unique
comma-separated fields in order. Dates use DDMMMYYYY. Clocks accept one
or two hour digits. Empty strings and signed second values remain unchanged.

## Volumes and service dates

1,965,004 complete records, 1,965,004 accepted, zero structural rejects,
zero records outside January. All 31 DATDEP dates present. 4,771 distinct
TRAIN_NO strings do not identify 4,771 journeys. Each row represents a
recorded call. No uniqueness rule on business fields was applied.

| Service date | Calls |
| --- | ---: |
| 2025-01-01 | 44,715 |
| 2025-01-02 | 71,349 |
| 2025-01-03 | 71,345 |
| 2025-01-04 | 46,585 |
| 2025-01-05 | 44,688 |
| 2025-01-06 | 73,310 |
| 2025-01-07 | 74,298 |
| 2025-01-08 | 74,444 |
| 2025-01-09 | 73,636 |
| 2025-01-10 | 74,251 |
| 2025-01-11 | 43,397 |
| 2025-01-12 | 41,081 |
| 2025-01-13 | 15,502 |
| 2025-01-14 | 73,393 |
| 2025-01-15 | 74,494 |
| 2025-01-16 | 74,684 |
| 2025-01-17 | 74,754 |
| 2025-01-18 | 44,664 |
| 2025-01-19 | 43,648 |
| 2025-01-20 | 75,081 |
| 2025-01-21 | 74,946 |
| 2025-01-22 | 74,524 |
| 2025-01-23 | 74,187 |
| 2025-01-24 | 75,393 |
| 2025-01-25 | 41,799 |
| 2025-01-26 | 41,035 |
| 2025-01-27 | 74,468 |
| 2025-01-28 | 74,584 |
| 2025-01-29 | 75,214 |
| 2025-01-30 | 74,891 |
| 2025-01-31 | 74,644 |

January 13 has the fewest observations (15,502), versus 75,393 on January 24.
The other Mondays (6, 20 and 27 January) averaged 74,286.33 calls.
January 13 recorded 79.13% fewer calls. On January 11,
[SNCB announced a strike-related alternative service](https://press.sncb.be/la-sncb-met-en-place-un-service-alternatif-ce-lundi-13-janvier--1-train-ic-sur-3-circulera)
starting January 12 at 22:00 and covering January 13. The drop is consistent
with this event. It measures recorded calls and cannot establish a train
cancellation rate or prove a single cause. Retain the day unchanged. A future
event calendar should preserve the source, announcement date, local start
and end, affected perimeter and planned versus observed service. Presence of all dates and exact reproduction of the file
cannot establish that all scheduled calls were published.

## Source values and diagnostics

| Metric | Arrival | Departure |
| --- | ---: | ---: |
| Empty delay | 95,940 | 95,773 |
| Zero seconds | 18,981 | 27,013 |
| Negative seconds | 500,067 | 333,970 |
| Empty actual and planned dates and clocks (each field) | 95,944 | 95,779 |
| Empty line | 95,960 | 95,790 |
| Delay present but clock comparison unavailable | 4 | 6 |
| Reported delay differs from actual timestamp minus planned timestamp | 414,179 | 145,060 |
| Difference exactly +50 s (included above) | 103,963 | 17 |

No cause inferred. Missing times do not establish cancellation or zero delay.
RELATION_DIRECTION is empty 99,162 times. THOP1_COD frequencies (literal)
are empty 195,513, `=` 983,858, P 248,306, D 532,608, V 2,341, C 1,187,
`)` 479, `>` 148, `(` 561, `<` 3. CIRC_TYP is 1 on every row.
Other columns have no empty strings. Code meanings remain unconfirmed.

628 distinct PTCAR_NO values matched 628 distinct ptcarid strings from
the snapshot captured 2026-12-26. All 1,965,004 rows matched Dutch names
and had both coordinates available. SQL verified 1,359 unique reference IDs
and unchanged row counts after the left join. No historical validity or
coordinate accuracy is implied. The national measure is a separate aggregate.
KPI perimeter analysis belongs to M4.

## Load evidence and resource use

| Source | Batch UUID | Rows | Transaction path (s) | Including checks (s) |
| --- | --- | ---: | ---: | ---: |
| Historical | fe92e716-01c7-4921-93b0-2ffbd3952f7d | 1,965,004 | 21.221 | 63.274 |
| National | be7be41e-5904-4705-af08-1f9f85a701e7 | 1 | 0.020 | 0.038 |
| Points | 1612053e-27f8-4aba-8331-be7d8001dd8c | 1,359 | 0.053 | 0.090 |

The standalone validation took 39.977 s, peak Windows Python working set
32,317,440 bytes. Load preflight repeated validation. Peak for the combined
load process was 47,439,872 bytes. These are process peaks, excluding PostgreSQL
and the Docker VM. Database size grew from 10,491,571 to 570,234,547 bytes.
Raw relation sizes including indexes and TOAST totaled 559,874,048 bytes,
including 97,951,744 bytes in table indexes. Historical table total
558,276,608 bytes. Cluster WAL position advanced 694,918,264 bytes during
loading. This is cluster activity, not retained WAL size. Peak temporary
disk and server RAM were not instrumented.

## Independent reconciliation and safeguards

[SQL](../../sql/raw/reconcile_2025_01.sql) and the [read-only runner](../../ingestion/reconcile_january.py)
reproduced the Python metrics, daily distribution, all empty counts, codes,
file hashes, counts and JSON payloads in 13.335 s. Sixteen input parts include
14 M1 pages, excluding the preview. An additional one-off streaming check
compared the ordered historical SQL cursor (2,000 rows per fetch, ordered
by part and row_no) to Python csv.reader with strict row pairing and position
checks. All 41,265,084 fields matched as text in 9.927 s. Lab counts remain
100, 1 and 1,359. Tests ran only in the pilot. 71 unit and 7 integration
tests passed before deployment after limiting new geography diagnostics
to full files. The first timing harness had a name collision before validation.
It was corrected locally without another acquisition.

The existing ingestion login can insert but cannot update historical rows,
delete batches, create raw objects or use lab. At M3-F the CLI rejected historical
publication and current_batch enforced historical_hold.
Require separate owner approval, review January 13 and unresolved diagnostics,
recheck the exact batch UUID, fingerprint and counts, then review a separate
transactional migration for changing the hold and selecting the approved
version. These were the M3-F gates. Migration 002 subsequently selected the approved versions in M3-G.

## Command record

Already executed. Do not repeat acquisition or deployment. The main deployment
requires existing role, lab and database and refuses an existing raw schema.
The main load used the CLI entry point with these arguments under a timing
wrapper. No --publish option was used.

```powershell
python -m ingestion fetch --source historical --month 2025-01 --full --max-mib 700
python -m ingestion.database --target main --deploy-raw
python -m ingestion load --target main --manifest data/ingestion/manifests/7fae6aa4bd7c4c0b8eaeb6408326c3b6.json
python -m ingestion load --target main --manifest data/ingestion/manifests/23d540372caf4d179d8a994cfed6c5eb.json
python -m ingestion load --target main --m1-points
```

Read-only checks for the M3-G published inventory, using the project venv

```powershell
python -m ingestion status --target main --source historical --month 2025-01
python -m ingestion.reconcile_january
```
