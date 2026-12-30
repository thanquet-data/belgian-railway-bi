# Belgian Railway Performance Analytics

An independent Business Intelligence case study exploring railway punctuality
and service reliability in Belgium using public data.

## Project status

[2025 performance analysis](docs/analysis/2025_PERFORMANCE.md) · [One-page decision brief](docs/analysis/DECISION_BRIEF.pdf) · [Read-only SQL](sql/analysis/annual_performance.sql)

504,904 of 21,322,158 eligible arrivals were at least 15 minutes late.
February had the highest rate (2.93%) and October the most cases (54,547).

**2025 warehouse and Power BI refresh approved.** [Annual evidence and monthly targets](docs/setup/ANNUAL_2025.md)
cover 22,427,357 observations, 365 service dates and 12 national statistics.
The owner verified all three pages after an approximately five-minute refresh.
See [monthly operations and synthetic CI](docs/setup/AUTOMATION.md).

**M5 approved and closed (January–February baseline).** All three DAX release checks passed in Desktop.
Monday 00:00 matched SQL (123 major delays / 2,036 eligible arrivals, 6.04%).
The 15 priority points accounted for 12,678 major delays among 273,500
eligible arrivals. The owner observed a full Windows refresh of about
54 seconds. Individual Performance Analyzer timings remain unmeasured.

M3 approved. [M4-A analytical design](docs/architecture/ANALYTICAL_MODEL_DESIGN.md)
and [SQL audit](docs/profiling/M4A_ANALYTICAL_AUDIT.md) are approved.
[dbt environment](docs/setup/DBT_PLAN.md) verified. [Sources and staging](docs/setup/DBT_PLAN.md#m4-b-and-m4-c-operations) verified. [M4-D intermediate views and delay sensitivity](docs/profiling/DELAY_SENSITIVITY.md) approved.

[Approved dimensional model](docs/architecture/ANALYTICAL_MODEL_DESIGN.md#power-bi-constellation)
initially contained four dimensions, 3,487,225 January–February observations and two
independent national monthly records. See [measure mapping](KPI_DICTIONARY.md),
[M4 release checks](docs/setup/M4_RELEASE.md) and
[local Power BI connection plan](docs/setup/POWER_BI_CONNECTION.md).
M4 approved. [January and February release](docs/setup/JAN_FEB_RELEASE.md).
The annual calendar extends through January 1, 2026 for overnight events. Refresh only after a fully
validated build. [M5-A Desktop import guide and queries](powerbi/README.md)
verified against the saved Rail.pbip project.

Open [Rail.pbip](powerbi/Rail.pbip) in Power BI Desktop. The approved pages
cover [Executive Overview](powerbi/OVERVIEW.md), [Operational Performance](powerbi/OPERATIONS.md)
and [Network Performance](powerbi/NETWORK.md). The geographic scatter uses
local coordinates. The cache is ignored by Git. A new checkout needs local
marts and reader credentials. See the [M5 audit](powerbi/VALIDATION.md).

**M3-G — [January 2025 historical profile](docs/profiling/2025_01_HISTORICAL_PROFILE.md).** All four sources support
planning. The CLI can check original M1 archives and bounded acquisitions.
See the [historical contract review](docs/profiling/HISTORICAL_SCHEMA.md).
The [raw pilot](docs/setup/RAW_LOAD.md) stores 7,451 observations across three
distinct grains. The [published main views](docs/setup/M3_OPERATIONS.md) expose 1,965,004
historical calls, one national monthly aggregate and 1,359 reference points.
The 314.23 MiB CSV matched all 41,265,084 SQL field values. Historical load
took 21.221 s after preflight, with a 45.24 MiB peak Python working set
for the load process. All 79 tests passed. No dbt implementation yet.
See the [approved design](docs/architecture/INGESTION_DESIGN.md)
and [M1 findings](docs/profiling/M1_SUMMARY.md).

Run from the repository root in PowerShell with Python 3.13:

```powershell
.\.venv\Scripts\python.exe -m ingestion --help
.\.venv\Scripts\python.exe -m ingestion fetch --help
.\.venv\Scripts\python.exe -m ingestion plan --source historical --month 2025-01
.\.venv\Scripts\python.exe -m ingestion validate --m1
.\.venv\Scripts\python.exe -m unittest discover -s tests/unit -v
```

See the [CLI guide](docs/setup/INGESTION_CLI.md) for all four sources and
the manifest format. Planning needs only the Python standard library and
the public TOML file. Docker and the M1 archives are optional for this step.

## PostgreSQL lab
The database starts with an empty `lab` schema. The [M2-D load guide](docs/setup/LAB_DATA_LOAD.md)
shows how to load and verify the three local sample tables.

Follow the [local database guide](docs/setup/LOCAL_DATABASE.md) to start,
check, connect to and stop PostgreSQL with Docker Compose.

## Business question

Which railway connections, measurement points and time periods should be
investigated first to improve punctuality and service reliability across
the Belgian railway network?

## Objectives

- Explore public railway data and build a reproducible local data pipeline.
- Develop a tested analytical model and validate performance indicators.
- Build interactive Power BI dashboards and recommend priorities for investigation.

## Initial scope

Discovery used a daily extract, a monthly aggregate and a point reference.
The last validated Desktop import covers all twelve service months of 2025.
Potential extensions include
cancellation analysis and monthly attribution of punctuality losses.

## Planned technology stack

| Technology | Purpose |
| --- | --- |
| Python 3.13 | Data discovery and ingestion |
| PostgreSQL | Relational data storage |
| SQL | Exploration and independent validation |
| Docker | Local database environment |
| dbt | Data transformation and testing |
| Power BI | Data visualization and reporting |
| Git and GitHub | Version control |
| GitHub Actions | Synthetic CI verified by the owner |

## Planned architecture

Public sources → Python → Raw file archive → PostgreSQL → dbt → Power BI

## Data sources and analytical principles

The project uses public Infrabel data and reference datasets.
See the [source register](DATA_SOURCES.md) for candidates and limitations.

- Preserve original files and document missing observations and data quality issues.
- Distinguish observed stops, reconstructed journeys and published official indicators.
- Never infer cancellation or zero delay from missing arrival data.
- Validate results with independent SQL queries and document assumptions and exclusions.

## Local development

Use Windows, Git, VS Code and Python 3.13. Open the repository root in
PowerShell. On first setup, if `.venv` is absent, run the following with
the Windows Python launcher or replace `py -3.13` with the path to your
Python 3.13 executable.

```powershell
py -3.13 -m venv .venv
```

Verify the environment directly without activating it.

```powershell
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -c "import sys; print(sys.executable); print(sys.prefix != sys.base_prefix)"
.\.venv\Scripts\python.exe -m pip --version
```

Expect Python 3.13.x, an executable and pip under `.venv`, and `True`.
Keep raw files under `data/` and
local secrets in `.env`. Review staged changes before committing.

## Reproduce M1 locally

Use the environment above with [requirements.txt](requirements.txt) and the
17 local JSON files listed in the [manifest](docs/profiling/SAMPLE_MANIFEST.md).
These files are excluded from Git. A clone alone cannot reproduce the snapshot.
For a fresh virtual environment, install dependencies once with
`.\.venv\Scripts\python.exe -m pip install -r requirements.txt`.
With the original inputs in place, run these read-only commands from the root.

```powershell
.\.venv\Scripts\python.exe -B analysis\inspect_samples.py
.\.venv\Scripts\python.exe -B analysis\profile_samples.py
.\.venv\Scripts\python.exe -B analysis\analyze_keys.py
```

## Documentation

- [Project brief](PROJECT_BRIEF.md)
- [Roadmap](ROADMAP.md)
- [KPI dictionary](KPI_DICTIONARY.md)
- [Decision log](DECISIONS.md)

## Disclaimer

This independent portfolio project is not affiliated with, commissioned by
or endorsed by Infrabel or SNCB/NMBS. Findings will depend on the availability,
quality and published definitions of the underlying data.
