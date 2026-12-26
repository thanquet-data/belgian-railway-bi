# Roadmap — Learning by building

Planning assumption: 20+ hours/week, beginner profile. Target 8 weeks, approximately 150–190 hours, adjustable after first week. Prioritize a verified working MVP over completing all Stretch items.

| Milestone | Target | Learn by doing | Exit criterion |
| --- | --- | --- | --- |
| M0 — Scope & setup | Week 1 | Git basics, terminal, VS Code, project documentation | Repository opened locally, baseline docs reviewed, installation checks run |
| M1 — Data discovery | Week 1–2 | Python basics, CSV, types, pandas or standard library, descriptive SQL reasoning | Real small sample, actual source profile, candidate keys and gaps documented |
| M2 — Storage & SQL | Week 2 | Docker concepts, PostgreSQL, SQL SELECT/JOIN/GROUP BY | Database starts locally; sample loaded; 5–10 independently checked queries |
| M3 — Ingestion | Week 3 | Python functions, logging, errors, repeatable loads, pytest | Archived source, audit metadata; same input rerun without inflated rows |
| M4 — Transformation | Week 4 | dbt sources/ref, staging, models, keys and tests | dbt build passes on actual sample; grain and reconciliation documented |
| M5 — BI MVP | Week 5 | Relationships, dates, DAX measures, filter context, visual choices | One page, verified KPIs, comparison to published data only on matching perimeter |
| M6 — Scale & automation | Week 6 | Incremental ingestion, missing batches, CI, scheduling | Larger history loaded incrementally, tests in Actions; persistent-data strategy documented |
| M7 — Final report | Week 7 | DAX, design, drill-through, analysis and scenarios | Three pages, validated measures and an analysis note based on actual results |
| M8 — Portfolio | Week 8 | README, documentation, video and interview preparation | Reproducible clean run; public repository reviewed, demo and CV entry |

## Weekly method
Approximately 25% learning, 55% implementation, 20% verification/documentation; adapt as needed. For each phase: learn one concept, implement a small task with Codex, execute and interpret results, explain it yourself, commit after review.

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
