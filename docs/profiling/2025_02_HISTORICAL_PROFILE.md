# February 2025 | Published historical profile

Acquired 2026-12-27 UTC via ingestion only. Both batches were loaded, then
replayed with zero inserts and identical UUIDs in Mission 027. The subsequent
[Mission 028 release](../setup/JAN_FEB_RELEASE.md) activated both batches.

## Acquisition and provenance

Windows C free 622.33 GiB, available RAM 6.33 GiB. Docker capacity 15.16 GiB,
virtual filesystem free 951.10 GiB (shared backing). PostgreSQL healthy.
Both catalogues pointed to the same [CSV](https://fr.ftp.opendatasoft.com/infrabel/PunctualityHistory/Data_raw_punctuality_202502.csv).
The [national endpoint](https://opendata.infrabel.be/api/explore/v2.1/catalog/datasets/nationale-stiptheid-per-maand/records?where=maand%3Ddate%272025-02-01%27&limit=1)
returned one record with all 11 fields. Each request succeeded on attempt one.

| Run ID | Payload | HTTP | Body bytes | Limit MiB | Seconds |
|---|---|---:|---:|---:|---:|
| a9ff025c09af47428fb5eac2961b81f6 | national | 200 | 285 | 5 | 0.673 |
| 6d1eda3473e24fddb19fad9b9f129bff | first catalogue | 200 | 163 | 5 | 0.586 |
| 90b40d69009949bcba55bf4f06ae150b | prefix | 206 | 1,048,576 | 1 | 0.360 |
| 202aeeb36ba94dac8158e8182c4718e8 | second catalogue | 200 | 163 | 5 | 0.572 |
| 2d3395cd7285458eab447639358d9ea0 | full CSV | 200 | 254,626,998 | 500 | 50.775 |

255,676,185 bytes (243.832 MiB) of 516 MiB total response body budget.
The January and February CSVs together occupy 557.06 MiB. Local JSON manifests
and validation reports use these run IDs in data/ingestion/{manifests,reports}.
The prefix covered bytes 0–1048575/254626998. Its 6,777 complete records
passed the schema check before full acquisition. The truncated tail was excluded.
The full file's first MiB matched byte for byte.

| Artifact | SHA-256 |
|---|---|
| Catalogue (both) | 89d8c0607056f0e844aea01a498d98e8bab9ad750c97a44cee2918635ef471ef |
| Prefix | 8e21d3b22ccb305727a63a13b2e43300b421fe0b3c54d44c9ffb25d02402c5dd |
| CSV | 1a3dd1495c5069f064dc6a786191c7400eff63af1af29ee409d99876d579e8c4 |
| National | 668bc2b48d66cdfbac1a09882e233cb501cd5a4cac1cbaf2ead04c4e0233c0a0 |

The full transfer and main load switches are closed again. Only the pinned
February CSV digest can pass local historical revalidation while closed.
Retain the original manifests and archived evidence. No new acquisition needed.

## Quality and comparison

UTF-8 without BOM, comma separator, 21 expected columns. 1,522,221 accepted,
zero rejects, all 28 service days. 7,438 observations have actual dates after
the service day, including 46 with actual March 1 events. Another count of
46 rows has planned March 1 events. These counts can overlap. No day reassignment.

| Field or finding | Arrival | Departure |
|---|---:|---:|
| Missing actual or planned clock (each field) | 77,471 | 77,349 |
| Missing reported delay | 77,466 | 77,343 |
| Blank line number | 77,477 | 77,358 |
| Negative seconds | 370,709 | 249,356 |
| Zero seconds | 13,992 | 19,994 |
| Reported without clocks | 5 | 6 |
| Published vs elapsed differences | 309,221 | 111,222 |
| Gap +50 s | 77,471 | 13 |
| Eligible | 1,444,750 | 1,444,872 |
| Under 360 s | 1,295,654 | 1,298,469 |
| At least 900 s | 42,370 | 41,499 |

93,664 directions and 156,984 THOP1_COD values are blank. All 629 observed
point IDs matched the 2026-12-26 snapshot, including Dutch labels and coordinate
availability for every row. Historical validity and commercial service remain
unproven. There are 5,160 distinct train numbers. No journey count is inferred.

| Indicator | January | February |
|---|---:|---:|
| Calls | 1,965,004 | 1,522,221 |
| Calls per service day | 63,387 | 54,365 |
| Eligible arrivals under six minutes | 91.6148% | 89.6802% |
| Major eligible arrivals | 2.2499% | 2.9327% |
| Positive eligible arrival minutes | 3.00 | 3.41 |
| Official national | 91.33% | 89.62% |
| Official neutralized | 93.64% | 93.00% |

Positive February arrival seconds total 216,941,831 over 1,060,054 positive
eligible events. National monthly counts are 80,189 and 83,214 neutralized
over 89,475. Published YTD 185,243 / 204,496 = 90.59% agrees with January
plus February. Do not sum YTD or compare official and all-call rates directly.

February 22–28 has 172,960 calls, averaging 24,709 daily versus 64,251
over February 1–21 (61.54% lower, equal weekday mix). February 24 is the
minimum at 19,479. The [SNCB announcement of 20 February 2025](https://press.sncb.be/greve-sur-le-rail--service-alternatif-du-vendredi-21-fevrier-a-22h-au-dimanche-02-mars-inclus)
describes alternative service during strike action from 21 February at
22:00 through 2 March inclusive. The comparison uses the seven complete
February service dates within that interval, excluding the partial opening
day. The observed drop is consistent with that context. It cannot identify
individual cancellations, quantify a train cancellation rate or establish
causality. Retain all observations. No March service file was consulted.

## Mission 027 reconciliation and isolated rehearsal

Full validation 39.40 s. Input revalidation 44.28 s. Historical load 21.51 s,
replay 0.58 s. National load 0.018 s, replay 0.009 s. Combined raw tables
including indexes increased from 559,923,200 to 1,052,876,800 bytes.
Candidate and January reconciliation took 11.70 and 13.65 s. The [SQL check](../../sql/analysis/february_candidates.sql)
takes the historical UUID. An independent Python CSV pass (10.46 s) agreed
on total, eligible, under-six, major and cross-date counts for both sides.

~~~powershell
.\.venv\Scripts\python.exe -B -m ingestion.reconcile_month --month 2025-02 --candidates 108836c8-fef8-4abb-9e40-407b9069da21 86119f3d-0bee-4e29-bbd7-bcd8c3d80880
.\.venv\Scripts\python.exe -B -m ingestion.reconcile_month --month 2025-01
~~~

[Rehearsal](../../scripts/rehearse_february.py) streamed a raw-only pg_dump
into a disposable, offline local PostgreSQL 17.12 container (15.07 s).
The actual 003 migration preserved three approvals. The [fixture](../../sql/raw/rehearse_february.sql)
tests the protections. The [shared request](../../sql/raw/005_february_request.sql)
pins the candidate IDs, batch fingerprints, manifest hashes and volumes.
Partial and unapproved full pointers failed. Unmodified 004 selected the two
additional versions in the clone only. Five pointers, 3,487,225 active calls,
two national records and 1,359 points were verified before ROLLBACK.
Three pointers and no registry remained after rollback. Total rehearsal
17.89 s excluding shutdown. The clone stopped. No live publication occurred during rehearsal.

80 unit and 10 isolated integration tests passed. dbt test on the existing
January release took 53.05 s with 77 passes and the known 10-row warning.
See the release report for the subsequent two-month controls.
