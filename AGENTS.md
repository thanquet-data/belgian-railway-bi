# Instructions for coding agents

## Project and priorities
Read PROJECT_BRIEF.md, ROADMAP.md, DATA_SOURCES.md and KPI_DICTIONARY.md before implementing anything. DECISIONS.md records approved choices. The owner is a beginner in Python, SQL, Power BI and Git, and new to Docker and dbt. Balance teaching and delivery.

## Workflow
- Work on one milestone at a time; propose a concise plan and stop for approval before starting a new milestone.
- Explain in French; code, filenames, identifiers, commit messages and public-facing technical documentation should be in English unless requested otherwise.
- Prefer small, understandable changes. Explain the command, purpose, output and one learning point. Do not silently add services, paid dependencies or complexity.
- At task completion, list files changed, tests actually run and results, limitations, and next verification. Do not claim a test passed unless executed.
- Show a proposed Git commit message; the owner reviews diffs and chooses when to commit or publish. Do not push, publish or expose secrets without explicit approval.

## Data correctness and security
- Preserve raw source bytes; make ingestion repeatable. Keep credentials, raw data, databases, caches and local configs out of Git; use a documented .env.example with placeholders.
- Profile actual source columns, nulls and candidate keys before implementing constraints. Do not fabricate missing rows, KPI values or source rules.
- Distinguish recorded stops, reconstructed journeys, and published official measures. Never assume a missing real arrival means a cancellation, or zero delay. Avoid join fan-out.
- Use small test fixtures labelled synthetic and small real samples. Reconcile results using independent SQL. Preserve known source limitations.
- Keep the project local initially; no public database, cloud hosting, account changes or paid services without owner approval.

## Scope and stopping points
Do not introduce Docker, dbt, automation or Power BI before the relevant milestone. For milestone 0, documentation only: no dependencies, downloads, or pipeline code unless the owner explicitly approves next steps.
