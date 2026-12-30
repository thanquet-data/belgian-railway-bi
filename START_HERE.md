# Reproducing the project

## Start with the evidence

Read the [decision brief](docs/analysis/DECISION_BRIEF.pdf) or inspect the
[annual SQL](sql/analysis/annual_performance.sql). The report definitions are
versioned. Local credentials, source archives, PostgreSQL volumes and the
Power BI Import cache are excluded. A clone alone cannot display the data.

## Fresh checkout

1. Follow the [Python 3.13 commands](README.md#reproduce-the-checks). Unit tests use synthetic data.
2. Inspect the [CI workflow](.github/workflows/ci.yml) for the disposable PostgreSQL 17 setup.
   Run the integration suite only on a dedicated test instance. The CI job binds
   port 5432 on its own runner. Do not copy its bootstrap over an existing local setup.
3. [Automation](docs/setup/AUTOMATION.md) explains the isolated dbt profile,
   test selection and approval gates. The first hosted run was confirmed by the owner.

## Reproducing the annual results with local data

The following guides record the original deployment. They include one-time
operations and pinned batch identifiers. Do not replay deployment scripts on
a populated database. Exact reproduction requires the original Infrabel
snapshots, manifests, approval evidence and matching point selection.
A new source revision or freshly generated UUID requires separate review.

| Stage | Documentation |
|---|---|
| Source contracts and access | [Inventory](DATA_SOURCES.md) · [CLI](docs/setup/INGESTION_CLI.md) |
| PostgreSQL and ingestion | [Docker Compose](docs/setup/LOCAL_DATABASE.md) · [Raw pilot](docs/setup/RAW_LOAD.md) · [Publication](docs/setup/M3_OPERATIONS.md) |
| Warehouse | [dbt setup](docs/setup/DBT_PLAN.md) · [Model](docs/architecture/ANALYTICAL_MODEL_DESIGN.md) · [Annual release](docs/setup/ANNUAL_2025.md) |
| Analysis | Run [annual_performance.sql](sql/analysis/annual_performance.sql) against railway_bi as railway_bi_reader in a SQL client. Compare with the [report](docs/analysis/2025_PERFORMANCE.md). |
| Power BI | [Desktop setup](powerbi/README.md) · [Annual checks](powerbi/checks/annual.dax) · [Acceptance values](powerbi/VALIDATION.md) |

On the existing annual installation, use the following read-only check.
It compares December with the local archives and marts without rebuilding.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.monthly --month 2025-12
```

The [original brief](PROJECT_BRIEF.md), [roadmap](ROADMAP.md) and
[decision log](DECISIONS.md) document how the scope evolved.
Earlier milestone reports retain their original sample sizes and test counts.

## Reproduce M1 locally

The original discovery scripts require the 17 local JSON files in the
[sample manifest](docs/profiling/SAMPLE_MANIFEST.md). After Python setup,
run these read-only commands from the repository root with the files in place.

```powershell
.\.venv\Scripts\python.exe -B analysis\inspect_samples.py
.\.venv\Scripts\python.exe -B analysis\profile_samples.py
.\.venv\Scripts\python.exe -B analysis\analyze_keys.py
```
