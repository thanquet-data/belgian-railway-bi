# Decision log

M4 approved and closed. [Monthly release proposal](docs/setup/MULTI_MONTH.md)
keeps January pinned and the December 2026 reference unchanged. February
acquisition and inactive loading were approved and completed. The switches
are closed again. Only the pinned February CSV is accepted for offline review.
The [owner-approved registry migration and February release](docs/setup/JAN_FEB_RELEASE.md)
committed together. Keep the approved-version FK and full-only protections.
Use ratios of summed monthly counts. Keep the latest annual cumulative snapshot separate.

| Status | Decision | Rationale |
| --- | --- | --- |
| Approved by owner | M4-A constellation with separate observation and national facts, month, date, point and relation dimensions | Defer train dimension and journey fact. Keep original values and anomalies. Review provisional KPI populations during M4 |
| Approved by owner | Use only the three published raw views and select a single reference version explicitly | Pin points batch UUID and capture date, check uniqueness and join cardinality before enrichment |
| Approved by owner | Isolate dbt Core 1.11.17 and dbt-postgres 1.11.0 in .venv-dbt | [Setup verified](docs/setup/DBT_PLAN.md) with a restricted railway_dbt login and three dedicated schemas |
| Approved by owner | Belgian railway performance | Belgian public data and operations BI |
| Approved by owner | Windows, GitHub, balanced learning/delivery | Owner's profile |
| Approved by owner | Python 3.13.x, local .venv with venv and pip in M0-B | Isolate the project without additional packages |
| Approved by owner | Add directories as needed, write technical documentation in English and explain in French | Keep the project accessible to beginners and portfolio readers |
| Approved by owner | Local first, Docker and PostgreSQL in M2, dbt in M4, Power BI in M5, GitHub Actions and J-1 ingestion in M6 | Introduce tools progressively |
| Approved by owner | Profile a small sample before a one-month MVP | Limit debugging time and validate coverage |
| Approved by owner | M1 discovery on local JSON with pandas in .venv | Use J-1 for practice and the direct Infrabel point reference for candidate matching |
| Approved by owner | Close M2 after the verified M2-D lab load, retain exercises and waive remaining SQL drills | Prioritize portfolio delivery and explain implementation choices |
| Approved by owner | Defer broader SQL/Python reconciliation to future validation phases | Preserve the completed M2-D load checks and track remaining evidence in the roadmap |
| Approved by owner | [M3 ingestion design](docs/architecture/INGESTION_DESIGN.md) using modular Python, Psycopg 3 COPY, immutable archives, JSON manifests and versioned PostgreSQL batches | Deliver incrementally. Live J-1 capture remains in M6 |
| Approved by owner | Seek a small, bounded January 2025 CSV excerpt before finalizing M3-D historical parsing and M3-E historical raw tables | Require reliable partial access and an approved transfer cap. If unavailable, keep the historical contract provisional. Full download remains in M3-F unless explicitly rescheduled |
| Candidate | January 2025 historical MVP | Catalogue and HEAD confirmed availability. CSV content, completeness and keys remain unchecked |
| Approved by owner | M3-G publication of three exact versions in railway_bi | [Release record](docs/setup/M3_OPERATIONS.md). No loader publication in main |
| Approved by owner | Accept file integrity, retain anomalies and January 13 | Add sourced event context later. Recorded calls are distinct from trains and journeys |
| Approved by owner | Candidate PTCAR_NO to ptcarid match | December 2026 reference cannot establish January 2025 validity. Operational points include more than commercial stations |
| Open | Journey and call identifiers | Test dates, operators, numbers, direction and repeated points before deciding |
| Approved by owner | M4-D published signed delay is primary, elapsed time is diagnostic | Require paired timestamps and reported seconds. Retain the five severity bands and unknowns. Keep national reporting independent |
| Approved by owner | M4-E/F physical marts at call and national month grain | Conformed month, service day, selected point and exact relation. No journey inference |
| Approved by owner | Local railway_bi_reader | Read analytics_marts only among project schemas, including future tables created there by railway_dbt |
| Proposed | Import a narrow validated snapshot after successful builds | Avoid mixed generations and dependence on local database uptime during interaction. Reassess annual memory and refresh cost |
| Approved by owner | All three pages delivered and validated in M5, superseding the one-page target | [M5-G sign-off](powerbi/VALIDATION.md) closes M5 with a local geographic scatter and a full refresh of about 54 seconds on Windows. Per-visual timings remain open |
| Approved by owner | Show official aggregates alongside independent operational metrics | Compare only compatible populations |
| Approved by owner | Keep repository private until M8 release review | Avoid premature disclosure of unfinished work or secrets |
| Open | Which persistence/refresh strategy for deployed pipeline | Local development first; CI runner is ephemeral |
| Open | Power BI publishing and PBIP format choice | Check local installation and account capabilities |

## Mission 036 | 2025 release
Owner approved strict September–December support for OP1_COD as verbatim
nullable raw text, with no business interpretation. Keep the existing KPI
rules and point snapshot. Publish the ten pairs together after validation,
then build once. [Results and remaining gates](docs/setup/ANNUAL_2025.md).
