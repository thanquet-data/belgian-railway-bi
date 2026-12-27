# M4-A | dbt installation and verification

Checked 2026-12-27. Windows 11 AMD64, CPython 3.13.17, local PostgreSQL
17.12. Setup completed. Only the minimal project exists. No dbt sources, models or facts were created.

## Version decision

Pin [dbt-core 1.11.17](https://pypi.org/project/dbt-core/1.11.17/) and
[dbt-postgres 1.11.0](https://pypi.org/project/dbt-postgres/1.11.0/).
Both releases list Windows, Python 3.13 and require Python >=3.10.
[Adapter metadata](https://pypi.org/pypi/dbt-postgres/1.11.0/json) permits
Core >=1.8.0rc1 and <2.0. Shared dbt-adapters and dbt-common ranges overlap
with [Core metadata](https://pypi.org/pypi/dbt-core/1.11.17/json).
Windows x64 wheels were listed for dbt-extractor 0.6.0 (cp39 abi3) and
psycopg2-binary 2.9.13 (cp313). The latter differs from ingestion Psycopg 3.
[Core 1.12.8](https://pypi.org/pypi/dbt-core/1.12.8/json) adds an experimental
parser dependency. No suitable Windows wheel was found for the listed
[parser releases](https://pypi.org/pypi/dbt-core-experimental-parser/json)
in its range at review. Avoid local builds initially. Metadata checks alone
do not establish full dependency resolution or connectivity.

## Reproduce the environment

Run from the repository root in PowerShell on Windows x64 with the existing
Python 3.13 ingestion environment. The initial pip dry run resolved both pins
as wheels, followed by installation in .venv-dbt. [requirements-dbt.txt](../../requirements-dbt.txt)
records all 55 installed distributions excluding pip. An offline pip dry run
checked all pins against this environment. A second fresh install was not run.
Use these commands on a new workstation. Stop on any nonzero exit.

```powershell
.\.venv\Scripts\python.exe -m venv .venv-dbt
$py = ".\.venv-dbt\Scripts\python.exe"
& $py -m pip install --dry-run --only-binary=:all: -r requirements-dbt.txt
& $py -m pip install --only-binary=:all: -r requirements-dbt.txt
& $py -m pip check
```

## Local bootstrap (already done here)

Prerequisites are the existing local PostgreSQL service, M3-G published views,
ignored admin .env and Git exclusions. Only on a fresh instance with no
railway_dbt role or analytics schemas, after authorization, run once

```powershell
git check-ignore .env.dbt .dbt-local/profiles.yml .venv-dbt/pyvenv.cfg dbt/logs/dbt.log dbt/target/manifest.json
.\.venv\Scripts\python.exe -B -m scripts.setup_dbt
```

The owner bootstrap uses the existing ingestion environment for Psycopg 3.
It creates the role, schemas and grants in one transaction. File operations
are separate from PostgreSQL rollback. If interrupted, inspect both before retrying.
Never replace an existing role. For an existing installation on another
workstation, restore the ignored .env.dbt securely from backup and copy
dbt/profiles.example.yml to .dbt-local/profiles.yml if missing. The secret file
contains only DBT_ENV_SECRET_RAILWAY_PASSWORD=<local value> on one line.
The wrapper passes it to the child process, sets DBT_PROFILES_DIR and runs
from dbt/ without modifying the global profile. Keep the local plaintext
secret private. Never display it or commit it. [Adapter guide](https://docs.getdbt.com/docs/core/connect-data-platform/postgres-setup).

## Verification commands

```powershell
$py = ".\.venv-dbt\Scripts\python.exe"
& $py scripts/run_dbt.py --version
& $py scripts/run_dbt.py debug
& $py scripts/run_dbt.py parse --no-partial-parse
& $py scripts/check_dbt.py
```

The version command may report a newer Core release. Keep approved pins.
Debug verified local connectivity and configuration. Parse succeeded with
no business models. The separate read-only check verified the effective
privileges across 10 raw relations and counted 1,965,004 calls, 1 monthly
aggregate and 1,359 points. EXPLAIN without ANALYZE refused UPDATE planning
with SQLSTATE 42501. No update was executed. All three analytical schemas
were empty. USAGE and CREATE were checked through permissions, without
creating test objects. Both environments passed pip check. The seven
entries in ingestion pip freeze --all were unchanged.

## Database boundary

Configured railway_dbt LOGIN on 127.0.0.1:5432, database railway_bi only in its
profile. No inheritance of ingestion or admin roles, no superuser, database
creation, role creation, replication or bypass privileges. Grant CONNECT,
USAGE on raw, SELECT on exactly raw.active_historical_calls,
raw.active_national_monthly and raw.active_operational_points. No raw writes
or base table access. No lab rights. Verify effective permissions including
PUBLIC and default view ownership semantics using PostgreSQL
[privileges](https://www.postgresql.org/docs/17/ddl-priv.html) and
[views](https://www.postgresql.org/docs/17/sql-createview.html).
PUBLIC can grant default database connection and temporary object access.
Do not silently change cluster-wide defaults.

Admin precreates analytics, analytics_intermediate and analytics_marts.
Grant USAGE and CREATE only in those dedicated schemas. dbt owns objects
it creates. No database-wide CREATE. Use target schema analytics for staging,
custom suffixes intermediate and marts using [dbt schema naming](https://docs.getdbt.com/docs/build/custom-schemas).
No custom schema macro initially. Keep credentials in a local secret variable
DBT_ENV_SECRET_RAILWAY_PASSWORD referenced by env_var in the user profile
outside Git. Never print it. Avoid overwriting an existing profiles.yml.

## Target layout (proposal only)

```text
.venv-dbt/                     ignored, local
requirements-dbt.txt           direct and transitive pins
dbt/
  dbt_project.yml
  models/
    staging/infrabel/          sources.yml + three stg_ views
    intermediate/              int_call_events, int_call_context
    marts/                     four dimensions and two facts
  tests/                       grain, fan-out and reconciliation tests
  macros/                      only shared parsing logic when needed
```

Only the environment, project configuration and profile template are implemented. M4-B requires separate approval.
