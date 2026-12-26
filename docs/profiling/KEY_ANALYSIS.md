# M1-F | Candidate keys and relationships

Run `.\.venv\Scripts\python.exe -B analysis\analyze_keys.py` from the repository root with pandas 3.1.2 and the [archived inputs](SAMPLE_MANIFEST.md). The daily page covers 100 Christmas Day 2026 records from S34-1, one operator and one departure date. Results are descriptive and impose no constraints.

## Journey grouping versus individual calls

T = train_no, D = datdep, O = train_serv, J = D + O + T, S = J + ptcar_lg_nm_nl. Distinct % divides distinct tuples by complete observations. A repeated group has more than one row. Excess counts all rows after the first in each group.

| Candidate | Incomplete | Complete | Distinct | Distinct % | Repeated groups | Rows in repeats | Excess | Max group |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| T | 0 | 100 | 19 | 19 | 18 | 99 | 81 | 10 |
| D + T | 0 | 100 | 19 | 19 | 18 | 99 | 81 | 10 |
| J | 0 | 100 | 19 | 19 | 18 | 99 | 81 | 10 |
| J + relation_direction | 0 | 100 | 19 | 19 | 18 | 99 | 81 | 10 |
| S | 0 | 100 | 100 | 100 | 0 | 0 | 0 | 1 |
| S + planned_time_arr | 8 | 92 | 92 | 100 | 0 | 0 | 0 | 1 |
| S + planned_time_dep | 6 | 94 | 94 | 100 | 0 | 0 | 0 | 1 |

Only the two time components have missing values (explicit nulls). J groups potential journeys. Repetition across points is expected. For example, train 1462 appears ten times. These counts cannot determine whether a number was reused for different journeys. Adding direction does not split groups here.

S distinguishes all sampled rows. Adding either time loses coverage without resolving any observed collision. A name can change and a journey may revisit a point. Before choosing keys, test multiple dates, operators, repeated calls, native point IDs and any source sequence. No historical CSV was inspected.

## Literal name candidates

The first 50 points covered 3 of 16 names. The full snapshot covers 14 consecutive pages (13 × 100 + 59), all 1,359 advertised rows, 1,359 distinct non-null ptcarid values, zero exact repeated records and all 50 initial IDs. This checks internal coverage, not historical validity.

Compared all ten Dutch/French name fields literally, including commercial variants. No case folding, fuzzy matching or whitespace changes. Count each distinct name/ID pair once. Two strings, ANDERLECHT-O and Anderlecht-O, each map to both 2050 and 2051. Neither appears in J-1. Across the 16 observed names, all 100 rows have one candidate, zero have none and zero have multiple. The long Dutch name alone covers all 100. A left merge onto one candidate list per name preserved 100 rows. No candidate was promoted to a confirmed identifier because the daily response lacks PTCAR_NO.

```text
       ptcar_lg_nm_nl    IDs
     NIEUWKERKEN-WAAS  [906]
   ANTWERPEN-CENTRAAL   [37]
                 ZELE [1265]
              LOKEREN  [748]
         SINT-NIKLAAS [1088]
        BEVEREN(WAAS)  [151]
          ZWIJNDRECHT [1278]
ANTWERPEN-LINKEROEVER [2291]
          DENDERMONDE  [319]
              BELSELE  [138]
              MELSELE  [819]
         LOKEREN-OOST  [749]
       ANTWERPEN-ZUID   [64]
    ANTWERPEN-BERCHEM  [139]
               SINAAI [1073]
    SINT-NIKLAAS-OOST [1089]
```

## Arrival discrepancy

Gap = reported delay minus (actual arrival timestamp minus scheduled arrival timestamp), in seconds. Eight rows lack inputs. Of 92 comparable arrivals, 76 agree and 16 differ by exactly +50 seconds.

| Point | Flagged / comparable | Scheduled minute:second within hour (flagged count) |
| --- | ---: | --- |
| NIEUWKERKEN-WAAS | 7/11 | 22:00 (3), 38:00 (4) |
| MELSELE | 3/4 | 14:00 (1), 46:00 (2) |
| BELSELE | 3/6 | 32:00 (3) |
| ZWIJNDRECHT | 2/6 | 10:00 (2) |
| SINAAI | 1/7 | 25:00 (1) |
| Other 11 points | 0/58 | None |

All comparable observations in these seven point/time combinations were flagged. All five points also have unflagged arrivals at other times. Of 82 planned arrivals on second 00, 16 were flagged, versus 0 of 10 on second 10. Scheduled times for flags span 11:38 to 19:32. These patterns are exploratory and selected after seeing the gaps.

- Antwerpen-Centraal to Dendermonde: 9/49. Flagged/comparable by affected train: 1462 (3/9), 1466 (1/3), 1467 (2/5), 1468 (3/9).
- Reverse: 7/43. Affected trains: 1482 (1/2), 1483 (2/4), 1484 (1/7), 1485 (1/7), 1488 (2/5).

Every affected train number also has matching timings. A schedule reference difference is one possibility. The data cannot establish a cause. Keep the published delays unchanged.

## Independent January 2025 national check

The single monthly record gives 100 × 105054 / 115021 = 91.33462585093157%, identical to published regelmaat at Python float precision (0.0 percentage points difference). Both round to 91.33% at two decimal places. This verifies internal arithmetic for the unneutralized measurement count only. No daily records were used to reconstruct the national measure.
