# Roadmap — Portfolio delivery

M0 and M1 approved. M2 closed with revised scope. M3-F approved.
M3-G published and verified the three [active views](docs/setup/M3_OPERATIONS.md).
January has 31 service dates. Source completeness remains unproven.
M3 and M4-A through M4-F approved. [dbt setup verified](docs/setup/DBT_PLAN.md).
[M4-G release evidence](docs/setup/M4_RELEASE.md) approved. M4 closed.
[January–February release](docs/setup/JAN_FEB_RELEASE.md) completed.
Owner registry migrated, five versions active, marts rebuilt and reconciled.
The [Power BI handoff](docs/setup/POWER_BI_CONNECTION.md) covers six marts.
M5-A through M5-G approved. **M5 closed.** All three Desktop release checks
passed, including Monday 00:00 (123 / 2,036, 6.04%) and the 15 priority points
(12,678 / 273,500). Full refresh took approximately 54 seconds on the owner's
Windows machine. Individual Performance Analyzer timings remain an optional
follow-up. See [M5-G validation](powerbi/VALIDATION.md).

M6 — [2025 warehouse](docs/setup/ANNUAL_2025.md) published and reconciled.
25 active versions, 365 service days, 22,427,357 calls. Owner approved the
warehouse and full Desktop refresh (about five minutes).
Mission 037 — [monthly automation and synthetic CI](docs/setup/AUTOMATION.md)
approved. Owner confirmed annual DAX and the first hosted CI run. M6 closed.
Mission 038 — [annual analysis and recommendations](docs/analysis/2025_PERFORMANCE.md)
approved. **M8 closed.** Mission 039 delivered the final repository presentation, authentic
[Desktop captures](docs/portfolio/screenshots/README.md), [demo](docs/portfolio/DEMO.md)
and [interview materials](docs/portfolio/CAREER.md). The demo deliverable is a recording script.
See [M4-B through M4-G acceptance gates](docs/architecture/ANALYTICAL_MODEL_DESIGN.md#m4-delivery-gates).
Week numbers are initial planning estimates.

| Milestone | Target | Learn by doing | Exit criterion |
| --- | --- | --- | --- |
| M0 — Scope & setup | Week 1 | Git basics, terminal, VS Code, project documentation | Repository opened locally, baseline docs reviewed, installation checks run |
| M1 — Data discovery | Week 1–2 | Python basics, CSV, types, pandas or standard library, descriptive SQL reasoning | Real small sample, actual source profile, candidate keys and gaps documented |
| M2 — Storage & SQL | Week 2 | Docker, PostgreSQL, sample loading | Closed after M2-D delivery. Remaining exercises waived. See scope below |
| M3 — Ingestion | Week 3 | Source contracts, archives, transactional loads and tests | [M3-A design and M3-B–G gates](docs/architecture/INGESTION_DESIGN.md). Traceable, repeatable loads with independent counts |
| M4 — Transformation | Week 4 | dbt sources/ref, staging, models, keys and tests | dbt build passes on actual sample; grain and reconciliation documented |
| M5 — Power BI | Week 5 | Three local pages, DAX, filter context and performance | Reconcile both months and weighted totals, check panels and record timings |
| M6 — Scale & automation | Week 6 | Incremental ingestion, missing batches, CI, scheduling | Larger history loaded incrementally, tests in Actions; persistent-data strategy documented |
| M7 — Final report | Week 7 | DAX, design, drill-through, analysis and scenarios | Three pages, validated measures and an analysis note based on actual results |
| M8 — Portfolio (closed) | Week 8 | README, documentation, demo and interview preparation | Three screenshots integrated, local links checked, recording script and CV entry delivered |

## M2 closeout and validation schedule

- M2-A–D delivered a local persistent PostgreSQL lab and a [verified sample replay](docs/setup/LAB_DATA_LOAD.md). Keep the lab and its scripts for reference.
- M2-E external SQL practice was reported by the owner. The [local exercise record](docs/learning/SQL_FUNDAMENTALS.md) remains separate. Remaining M2-E and M2-F exercises are waived. The original 5–10 query exercise target is retired.
- M2-G full SQL/Python reconciliation is deferred. Check source-to-raw counts and replays at M3-G, reconcile typed values, keys, joins and delays in M4, then check comparable KPI populations independently in M5. Record input versions, queries, expected and actual results and unexplained differences at each gate.

## Delivery method

Agree on one bounded step, document decisions and evidence, then review the diff. Explain concepts through actual portfolio tasks. The owner chooses when to commit or publish.

## Week 1 — detailed
1. Create a private GitHub repository; clone/open it locally. Learn status, diff, add, commit, push.
2. Install/check Git, Python, VS Code and Codex. Sign in with existing ChatGPT account.
3. Review documentation and Git settings (M0-A). Create and verify a local Python 3.13 virtual environment (M0-B). Review changes before the owner commits documentation and Git settings.
4. Ask Codex to plan a small source inventory and data profiling task (no full history).
5. After approval, fetch a tiny actual dataset sample; record provenance and inspect schema, dates, missingness and duplicates.
6. Explain what one observation represents, why proposed keys are not yet proven, and what cannot be inferred. Commit reviewed profiling report.
7. Introduce Docker and PostgreSQL in M2 and Power BI in M5.

## Definition of done for any milestone
A working result, documented reproduction steps, actual test evidence, review of diff, owner can explain design and limitations. Stop when scope is unclear rather than implementing guesses.
