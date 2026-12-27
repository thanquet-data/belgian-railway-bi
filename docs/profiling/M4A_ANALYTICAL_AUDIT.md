# M4-A | Grain, keys and relationships

2026-12-27. [Repeatable SQL](../../sql/analysis/m4a_active_profile.sql) uses only
the three published views in railway_bi. Run the entire script in a fresh
DBeaver session. Each result depends on the [M3-G selection](../setup/M3_OPERATIONS.md).
Counts below apply to January 2025 and the December 2026 reference only.

## Observation identity vs journey inference

| Candidate | Measurement | Decision |
| --- | --- | --- |
| batch_id, part, row_no | 1 historical batch, 1 part, 1,965,004 distinct positions from 1 through 1,965,004. Other views have 1/1 and 1,359/1,359 distinct triples | Keep source and triple for lineage within a version. Position can change on revision |
| All 21 input fields | 0 repeated groups, 0 excess rows | No deduplication rule |
| TRAIN_NO | 4,771 values. 4,650 reused on multiple days, 63 span multiple relations, 689 span multiple known directions. 17400 spans SNCB/NMBS and THI-FACT | Text filter, no train dimension keyed by number |
| DATDEP, TRAIN_NO | 104,054 groups, 4,049 singleton groups, maximum 76 rows. No group spans multiple operators, relations or nonempty directions | Include operator defensively. A group is only a candidate, no journey count |
| DATDEP, TRAIN_SERV, TRAIN_NO, PTCAR_NO | No empty components. 1,965,000 groups. Four groups occur twice, four excess records | Cannot identify a call uniquely |
| Previous key plus both planned dates and clocks | No remaining collisions, blanks included | Diagnostic only. Times may be missing, revised or tied |

Revisited point examples (all SNCB/NMBS), shown with planned arrivals in file order

| Service date | Train | Point | Arrival pair |
| --- | --- | --- | --- |
| Jan 5 | 2619 | 718 | 20:32:31 / 20:43:55 |
| Jan 6 | 1513 | 715 | 15:04:00 / 15:25:46 |
| Jan 6 | 1537 | 523 | empty / 15:22:45 |
| Jan 16 | 1972 | 61 | 00:58:00 / 01:09:00 |

Take planned arrival, falling back to planned departure. Every row has an
anchor. 18,640 groups have fewer distinct anchors than rows. In file order
there are 33,553 adjacent ties and 123 backward steps within candidate groups.
File order alone cannot establish sequence. Require external semantics or
independent sequence evidence for splitting, joining, terminus selection and
journey KPIs. Do not silently sort away ambiguity.

## Scope and join checks

| Operator label | Calls | Numbers | Relations | Known directions | Empty directions |
| --- | ---: | ---: | ---: | ---: | ---: |
| SNCB/NMBS | 1,942,119 | 4,655 | 110 | 267 | 99,159 |
| THI-FACT | 22,183 | 115 | 2 | 9 | 3 |
| EURSLEEPER | 702 | 2 | 1 | 2 | 0 |

111 relation labels. Of these, 2 have no known direction, 86 have two,
19 have four, 2 have six and 2 have eight. Each of 276 nonblank direction
labels maps to one relation here. There are 281 relation/direction pairs
including blanks and 282 triples including operator. Preserve direction
as supplied, never infer a binary outbound/return code.

The reference has 1,359 unique text IDs and 1,359 distinct long Dutch names.
A left join by exact PTCAR_NO = ptcarid yields 1,965,004 rows, all matched,
all Dutch names equal. Use IDs. Recheck before each release.

| Reference class | Snapshot points | Used IDs | Calls |
| --- | ---: | ---: | ---: |
| Station | 425 | 298 | 1,027,533 |
| Stopplaats | 325 | 323 | 931,057 |
| Diensthalte | 14 | 4 | 6,407 |
| Rooster | 131 | 1 | 5 |
| Dienstinstallatie | 37 | 2 | 2 |
| Seven other classifications | 427 | 0 | 0 |

Some unused classifications have numeric or ambiguous English labels (e.g.
6, 8). Retain source codes. Service at a commercial location cannot be
inferred for an individual train from a point classification. The national
view has one row and one distinct maand. A month join onto calls would
replicate that aggregate 1,965,004 times. Keep it independent.

## Dates, codes and eligibility

- Compared with DATDEP, 9,173 planned and 9,811 actual arrivals and 8,289
  planned and 8,967 actual departures have a different nonempty date.
  355 rows have at least one actual event on February 1 (343 arrivals,
  315 departures). Actual and planned arrival dates differ on 938 rows.
  Preserve all events. Use full dated timestamps for elapsed seconds.
- All 95,944 missing arrival clocks coincide with the first file row in
  a candidate group. All 95,779 missing departure clocks coincide with
  the last. No row lacks both planned clocks. Planned and actual clock
  presence agree by event. Endpoint non-applicability is plausible, unverified.
  Keep a separate missing reason flag, never infer cancellation.
- [Code frequencies and source blanks](2025_01_HISTORICAL_PROFILE.md)
  were checked again. CIRC_TYP is always 1. THOP1_COD D and P have equal
  planned clocks on 532,349/532,608 and 248,213/248,306 rows respectively.
  Even '=' has 125,276 such rows. Do not decode these as stop/pass indicators.
- Published delays present: 1,869,064 arrivals and 1,869,231 departures.
  Four and six respectively have insufficient clocks. No computed delay lacks
  a reported value. Reported minus clock delay differs from zero 414,179
  and 145,060 times, including +1 second 281,182 and 138,059 times and
  +50 seconds 103,963 and 17 times. No cause assumed.
- Proposed complete measured arrival cohort: 1,869,060 rows. Among them
  541 have 359 s and 579 have 360 s. See [KPI contract](../../KPI_DICTIONARY.md)
  for numerator and scope. No commercial subset has been established.
