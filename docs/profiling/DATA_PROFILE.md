# M1-E | Local sample quality profile

## Findings and limits

**Daily arrivals warrant investigation.** On 16 of 92 comparable records, reported arrival delay exceeds actual minus planned arrival by exactly 50 seconds. For example, 11:38:05 versus 11:38:00 gives 5 seconds while the source reports 55. A second calculation using Python clock components confirmed all 16 differences. A different schedule reference or reporting convention could explain the pattern. Neither is confirmed. Preserve both inputs and the reported delays until the producer's convention is established. All 94 comparable departures agree.

The 100 daily records cover one relation and one departure date, Christmas Day 2026. A holiday timetable and default page order may affect the sample. Missing arrivals (8) and departures (6) may reflect origin and terminal events as described in the [register](../../DATA_SOURCES.md). Roles were not verified. Missing data cannot establish cancellation. Negative delays represent early events under the published definition.

January 2025 has one national aggregate in this filtered response. Only individual values are shown because a distribution over one month would be uninformative. The 50 reference points have four classification labels per language and no top-level nulls. Their historical validity is unknown. The coordinate ranges describe this snapshot only. Neither the samples nor the absence of exact duplicates support network-wide conclusions, time comparisons or key constraints.

## Reproduction and definitions

From the repository root with the [archived inputs](SAMPLE_MANIFEST.md), Python 3.13.17 and pandas 3.1.2, run:

```powershell
.\.venv\Scripts\python.exe -B analysis\profile_samples.py
```

The output below starts at the daily heading. Two runs produced identical output. See the [dictionary](DATA_DICTIONARY.md) for source types and units.

- Each table uses the union of observed top-level record keys. Absent counts omitted keys within that union. Null counts explicit JSON nulls. Missing % includes both. A field absent throughout, such as the historically documented PTCAR_NO in J-1, is outside the table.
- Zero counts numeric zeros only. A dash means inapplicable. Distinct excludes missing values. Text identifiers stay strings. Object columns contain nested JSON. Duplicate rows count additional occurrences after the first, comparing complete JSON records with sorted object keys.
- Dates and times are parsed separately for ranges and combined for timestamp comparisons. Invalid counts exclude missing values. Timestamps use supplied local clock values without timezone assumptions.
- Statistics use all reported non-null signed seconds, including early events, zeros and flagged differences. Standard deviation is the sample estimate. The 50% value is the median. No raw value was corrected.

## daily_punctuality / sample_20261226.json

100 rows, 18 columns, 0 repeated rows.

| Field | pandas dtype | Absent | Null | Missing % | Zero | Distinct |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| datdep | string | 0 | 0 | 0.00 | - | 1 |
| train_no | string | 0 | 0 | 0.00 | - | 19 |
| relation | string | 0 | 0 | 0.00 | - | 1 |
| train_serv | string | 0 | 0 | 0.00 | - | 1 |
| line_no_dep | string | 0 | 6 | 6.00 | - | 4 |
| real_time_arr | string | 0 | 8 | 8.00 | - | 92 |
| real_time_dep | string | 0 | 6 | 6.00 | - | 94 |
| planned_time_arr | string | 0 | 8 | 8.00 | - | 91 |
| planned_time_dep | string | 0 | 6 | 6.00 | - | 92 |
| delay_arr | Int64 | 0 | 8 | 8.00 | 1 | 78 |
| delay_dep | Int64 | 0 | 6 | 6.00 | 3 | 68 |
| relation_direction | string | 0 | 0 | 0.00 | - | 2 |
| ptcar_lg_nm_nl | string | 0 | 0 | 0.00 | - | 16 |
| line_no_arr | string | 0 | 8 | 8.00 | - | 3 |
| planned_date_arr | string | 0 | 8 | 8.00 | - | 1 |
| planned_date_dep | string | 0 | 6 | 6.00 | - | 1 |
| real_date_arr | string | 0 | 8 | 8.00 | - | 1 |
| real_date_dep | string | 0 | 6 | 6.00 | - | 1 |

- datdep: 2026-12-25 to 2026-12-25 (0 invalid)
- planned_date_arr: 2026-12-25 to 2026-12-25 (0 invalid)
- planned_time_arr: 10:24:10 to 23:31:10 (0 invalid)
- real_date_arr: 2026-12-25 to 2026-12-25 (0 invalid)
- real_time_arr: 10:28:20 to 23:32:04 (0 invalid)
- arr: 92 comparable, 16 mismatches
- Reported minus calculated: +50 seconds on 16 rows
- delay_arr (seconds): 9 negative, 1 zero, 82 positive
- delay_arr statistics: count = 92.0, mean = 76.43, std = 121.27, min = -51.0, 25% = 14.0, 50% = 46.5, 75% = 83.25, max = 819.0
- planned_date_dep: 2026-12-25 to 2026-12-25 (0 invalid)
- planned_time_dep: 06:27:00 to 23:32:00 (0 invalid)
- real_date_dep: 2026-12-25 to 2026-12-25 (0 invalid)
- real_time_dep: 06:27:42 to 23:32:31 (0 invalid)
- dep: 94 comparable, 0 mismatches
- delay_dep (seconds): 2 negative, 3 zero, 89 positive
- delay_dep statistics: count = 94.0, mean = 82.39, std = 135.85, min = -3.0, 25% = 12.25, 50% = 42.0, 75% = 83.0, max = 841.0

## monthly_punctuality / sample_20261226.json

1 rows, 11 columns, 0 repeated rows.

| Field | pandas dtype | Absent | Null | Missing % | Zero | Distinct |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| jaar | string | 0 | 0 | 0.00 | - | 1 |
| maand | string | 0 | 0 | 0.00 | - | 1 |
| regelmaat | Float64 | 0 | 0 | 0.00 | 0 | 1 |
| tel | Int64 | 0 | 0 | 0.00 | 0 | 1 |
| reg | Int64 | 0 | 0 | 0.00 | 0 | 1 |
| min_rt | Int64 | 0 | 0 | 0.00 | 0 | 1 |
| regelmaatneutralisatie | Float64 | 0 | 0 | 0.00 | 0 | 1 |
| reg_neutr | Int64 | 0 | 0 | 0.00 | 0 | 1 |
| tel_ytd | Int64 | 0 | 0 | 0.00 | 0 | 1 |
| reg_ytd | Int64 | 0 | 0 | 0.00 | 0 | 1 |
| regelmaat_ytd | Float64 | 0 | 0 | 0.00 | 0 | 1 |

- jaar: 2025 to 2025 (0 invalid)
- maand: 2025-01 to 2025-01 (0 invalid)
- regelmaat: 91.33462585093157
- tel: 115021
- reg: 105054
- min_rt: 207661
- regelmaatneutralisatie: 93.63942236635049
- reg_neutr: 107705
- tel_ytd: 115021
- reg_ytd: 105054
- regelmaat_ytd: 91.33462585093157

## operational_points / sample_20261226.json

50 rows, 18 columns, 0 repeated rows.

| Field | pandas dtype | Absent | Null | Missing % | Zero | Distinct |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| geo_point_2d | object | 0 | 0 | 0.00 | - | 50 |
| geo_shape | object | 0 | 0 | 0.00 | - | 50 |
| ptcarid | string | 0 | 0 | 0.00 | - | 50 |
| taftapcode | string | 0 | 0 | 0.00 | - | 50 |
| symbolicname | string | 0 | 0 | 0.00 | - | 50 |
| shortnamefrench | string | 0 | 0 | 0.00 | - | 50 |
| shortnamedutch | string | 0 | 0 | 0.00 | - | 50 |
| longnamefrench | string | 0 | 0 | 0.00 | - | 50 |
| longnamedutch | string | 0 | 0 | 0.00 | - | 50 |
| commercialshortnamefrench | string | 0 | 0 | 0.00 | - | 50 |
| commercialshortnamedutch | string | 0 | 0 | 0.00 | - | 50 |
| commercialmiddlenamefrench | string | 0 | 0 | 0.00 | - | 50 |
| commercialmiddlenamedutch | string | 0 | 0 | 0.00 | - | 50 |
| commerciallongnamefrench | string | 0 | 0 | 0.00 | - | 50 |
| commerciallongnamedutch | string | 0 | 0 | 0.00 | - | 50 |
| classification | string | 0 | 0 | 0.00 | - | 4 |
| class_en | string | 0 | 0 | 0.00 | - | 4 |
| class_fr | string | 0 | 0 | 0.00 | - | 4 |

- lat: 50 values, 49.642860220583295 to 51.32595626708019
- lon: 50 values, 3.216852878416066 to 5.842544281523553
