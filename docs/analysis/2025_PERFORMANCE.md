# Belgian railway performance | 2025

[One-page decision brief](DECISION_BRIEF.html) · [Reproducible SQL](../../sql/analysis/annual_performance.sql) · [Definitions](../../KPI_DICTIONARY.md)

**Start with EURST and the Thursday–Friday evening peak.** The EURST label represents 1.37% of eligible arrivals and 10.94% of major arrival delays. The two evening slots together recorded 16,444 major delays. These populations overlap with geographic groups and must never be added together.

## Timing matters when choosing a benchmark

The 365 service dates contain 22,427,357 recorded calls. Of these, 21,322,158 (95.07%) have both arrival timestamps and a published delay. Among those, 19,540,969 were under six minutes (91.65%) and 504,904 were at least 15 minutes late (2.37%). Departures under six minutes accounted for 19,570,381 of 21,323,722 eligible departures (91.78%). National punctuality is an independent official series, 1,199,775 / 1,307,673 (91.75%). All pooled rates use sums of counts.

The last two columns show any disagreement in seconds between published and recalculated delays, divided by eligible arrivals or departures. Months follow service date.

| Month | Eligible arrivals | Major | Under 6 % | Major % | National % | Arrival mismatch % | Departure mismatch % |
|---|---:|---:|---:|---:|---:|---:|---:|
| 01 | 1869060 | 42052 | 91.61 | 2.25 | 91.33 | 22.16 | 7.76 |
| 02 | 1444750 | 42370 | 89.68 | 2.93 | 89.62 | 21.40 | 7.70 |
| 03 | 1559568 | 37732 | 91.29 | 2.42 | 91.89 | 22.63 | 8.02 |
| 04 | 1682641 | 41286 | 91.55 | 2.45 | 91.72 | 23.11 | 7.65 |
| 05 | 1825593 | 44836 | 91.33 | 2.46 | 91.52 | 22.71 | 7.27 |
| 06 | 1833399 | 45855 | 90.86 | 2.50 | 90.88 | 25.91 | 14.92 |
| 07 | 1822921 | 41275 | 93.01 | 2.26 | 93.39 | 34.85 | 33.22 |
| 08 | 1770020 | 38892 | 93.43 | 2.20 | 93.76 | 34.98 | 32.98 |
| 09 | 1917969 | 42028 | 91.91 | 2.19 | 91.98 | 35.69 | 33.96 |
| 10 | 1957224 | 54547 | 89.71 | 2.79 | 89.78 | 35.58 | 33.92 |
| 11 | 1669919 | 34944 | 91.75 | 2.09 | 91.57 | 35.53 | 33.57 |
| 12 | 1969094 | 39087 | 93.22 | 1.99 | 93.22 | 35.94 | 33.70 |

February had the lowest arrival punctuality and highest major rate. October had 12,177 more major arrivals despite a lower rate, with 512,474 more eligible arrivals. July and August both exceeded 93% under six minutes, yet **July 1** (5,060 / 62,615, 8.08%) and **August 7** (5,022 / 62,980, 7.97%) were the two worst days by both major count and rate. February 3 followed at 7.67%, April 30 at 7.14% and October 23 at 6.29%. One year establishes within-year variation, not repeatable seasonality. Volumes reflect service and recording mix. They cannot establish cancellations.

## Four decisions for investigation

### 1 · Review the EURST label first

| Relation label | Eligible | Major | Major % |
|---|---:|---:|---:|
| EURST | 292,924 | 55,240 | 18.86 |
| IC 16-1 | 660,601 | 21,510 | 3.26 |
| IC 01 | 543,783 | 18,570 | 3.41 |
| INT | 233,693 | 17,680 | 7.57 |
| P | 769,531 | 15,477 | 2.01 |
| ICE | 108,764 | 14,927 | 13.72 |
| TGV | 10,992 | 1,721 | 15.66 |

Among labels with at least 10,000 eligible arrivals, EURST leads on both measures. TGV ranks second on rate but 61st on count. Every eligible arrival has a non-empty label. **Ask operations to compare EURST directions and successive points in July (5,945 / 24,761, 24.01%) against March (3,130 / 24,336, 12.86%).** Check mix and repeated observations before attributing delay. Labels pool directions and can group different services. A single delayed movement can generate many rows.

### 2 · Use a short annual point list and a separate volume check

At a fixed 4% major rate, the minimum volume determines which points qualify. These are analytical screens, not official standards. Counts use unique point keys across all 676 observed points.

| Minimum eligible | Meet volume | Meet both | Eligible in group | Major in group |
|---:|---:|---:|---:|---:|
| 10,000 | 552 | 16 | 1,196,200 | 57,912 |
| 25,000 | 311 | 14 | 1,154,055 | 54,968 |
| **50,000** | **109** | **10** | **998,859** | **46,170** |
| 60,000 | 65 | 10 | 998,859 | 46,170 |
| 100,000 | 25 | 5 | 594,973 | 26,523 |

Choose 50,000 for annual prioritization. It retains 79.72% of major events in the original screen and gives the same ten points as 60,000. Their pooled rate is 4.62%. Keep the 10,000 reference line for shorter selections in Power BI. The subtitle identifies both rules. The annual list includes only 9.14% of all major arrivals.

| Point ID and name | Eligible | Major | Major % |
|---|---:|---:|---:|
| 504 Halle | 130,174 | 6,663 | 5.12 |
| 37 Antwerpen-Centraal | 140,986 | 5,711 | 4.05 |
| 811 Mechelen-Nekkerspoel | 107,939 | 4,900 | 4.54 |
| 1083 Sint-Katelijne-Waver | 107,937 | 4,635 | 4.29 |
| 336 Duffel | 107,937 | 4,614 | 4.27 |
| 590 Hove | 99,075 | 4,451 | 4.49 |
| 644 Kontich-Lint | 99,019 | 4,412 | 4.46 |
| 764 Antwerpen-Luchtbal | 66,355 | 3,973 | 5.99 |
| 866 Mortsel-Oude God | 75,944 | 3,881 | 5.11 |
| 27 Angleur | 63,493 | 2,930 | 4.61 |

**Begin at Halle and compare the relation mix with Antwerpen-Luchtbal.** EURST accounts for 3,567 of Halle's 6,663 major arrivals (53.53%). Check Bruxelles-Midi separately for absolute burden (11,710 / 306,859, 3.82%) and Hergenrath for a high rate below the annual volume floor (1,884 / 19,532, 9.65%). A point records delay and may be downstream of its origin. The 26 December 2026 reference cannot certify 2025 geography or commercial stop status.

### 3 · Investigate Thursday and Friday from 18:00 to 18:59

Friday recorded 8,393 / 216,099 (3.88%) and Thursday 8,051 / 212,268 (3.79%). These were the top two weekday-hour cells by major count among cells with 10,000+ eligible arrivals. Together they reached 3.84%, versus 2.34% outside these slots. June reached 2,112 / 34,515 (6.12%) against August's 816 / 34,129 (2.39%). **Compare relation mix and event logs across these months before considering timetable changes.**

Across full days Monday had the highest rate (2.72%) and Saturday the lowest (1.83%). The 01:00 hour reached 6.41% but only 853 major arrivals, versus 42,583 at 18:00. Weekday is the service weekday and hour is scheduled arrival time. 10,099 of 13,299 observations at 01:00 were planned on a different date. Neither selected evening slot had this issue.

### 4 · Audit the clock discrepancy before changing any KPI

Departure mismatches rose from 642,923 / 8,382,252 in January–May (7.67%) to 14.92% in June and 33.57% in July–December. Arrival mismatches rose from 23.05% in H1 to 35.44% in H2. The increase starts before the September schema change.

Of 3,728,971 H2 departure disagreements, 3,717,022 (99.68%) were within 60 seconds. Only 1,374 departures crossed the six-minute boundary and 144 crossed 15 minutes. Published values yielded 1,200 fewer under-six departures than recalculation, a net difference of −0.011 percentage points. **Audit the 1,374 threshold crossings first and compare source timestamp conventions around June.** Keep published values primary. No causal mechanism or financial impact has been established.

## Reproduction and limits

Run the linked SQL as railway_bi_reader on railway_bi with the approved 2025 marts. It uses a repeatable read-only snapshot. Results are descriptive, conditional on observed eligible events. Missing clocks are excluded from rate denominators. Rates pool observations rather than averaging group percentages. Repeated calls are correlated. No estimates of unique trains, passenger impact, savings or causal effects are made. All evidence comes from the local Infrabel release documented in [the annual validation](../setup/ANNUAL_2025.md).
