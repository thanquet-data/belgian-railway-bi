# M4-A | dbt installation and verification

Checked 2026-12-27. Windows 11 AMD64, CPython 3.13.17, local PostgreSQL
17.12. Setup completed. Three sources and three staging views are now implemented.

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
Debug verified local connectivity and configuration. The initial M4-A parse ran before staging existed. The separate read-only check verified the effective
privileges across 10 raw relations and counted 1,965,004 calls, 1 monthly
aggregate and 1,359 points. EXPLAIN without ANALYZE refused UPDATE planning
with SQLSTATE 42501. No update was executed. All three analytical schemas were empty at M4-A. USAGE and CREATE were checked through permissions, without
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

## Target layout (intermediate and marts pending)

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

## M4-B and M4-C operations

Use the repository root with the local service running. Stop on a nonzero
exit. No package download or dbt deps step is required. The initial gate
ran with test --select source:infrabel before any models existed. After
models exist use cautious selection to exclude mixed source/model tests.

```powershell
$py = ".\.venv-dbt\Scripts\python.exe"
& $py scripts/run_dbt.py test --select source:infrabel --indirect-selection cautious --no-use-colors
& $py scripts/run_dbt.py run --select path:models/staging --no-use-colors
& $py scripts/run_dbt.py test --no-use-colors
& $py scripts/run_dbt.py docs generate --static --no-use-colors
```

Open dbt/target/static_index.html locally. The catalog and manifest describe
three raw sources (24, 4 and 4 columns) and three analytics views (29, 14 and
23 columns). The generated graph matches the [architecture](../architecture/ANALYTICAL_MODEL_DESIGN.md#implemented-m4-bc-lineage).
Artifacts and logs stay ignored. A later dbt command can replace run_results.json.

### Quality gates

* Permanent tests cover provenance, mandatory fields, uniqueness, one historical
  batch per service month, one national row per month, snapshot selection,
  JSON keys, conversions, aggregate arithmetic and raw/staging parity.
  The source technical gate covers nulls and positive unique part/row positions.
* Only source_release_2025_01 and staging_baseline_2025_01 carry
  tag:baseline_2025_01. Run test --exclude tag:baseline_2025_01 for general
  checks on other releases, keeping the complete suite for this release.
  Reapprove the point UUID/date mapping separately when a snapshot changes.
* The point macro checks the configured pair against the release record.
  Source tests and the model pre-hook reject an empty, duplicate or invalid
  selected ID set. A wrong UUID failed compilation as expected. A synthetic
  different batch produced the expected missing-selection violation. Filters
  never select the newest version automatically. Since views are live, rerun
  gates immediately after a raw pointer change, before using downstream data.
* The only warning is a reported delay without enough timestamps for comparison.
  Investigate changes in its ten records. Never fill them with zero. Other
  errors block acceptance. A synthetic 31FEB2025 failed explicitly in dbt show.
  Valid leap day, midnight, signed, zero, blank and 359/360 cases are tested.

### Measured results on 2026-12-27

The initial 22 source tests passed in 1.42 s, repeated with cautious selection
in 1.44 s. An early pre-hook resolved to the target during parsing. Deferring
the source lookup fixed the build. Creating all three views took 0.30 s.
Initial YAML uniqueness tests were misplaced on snapshot date and year.
They now check point ID and reporting month. Final suite (including source
tests) took 16.26 s with two threads, 47 passes, one warning, zero errors.
View creation measures DDL, not the cost of evaluating every transformation.

[Independent read-only SQL](../../sql/analysis/m4c_staging_check.sql) took 4.72 s
including local connection. It returned 1,965,004 calls across 31 service
dates, one January aggregate and 1,359 distinct points with coordinates.
355 January rows include real February 1 events. Negative arrivals/departures
remain 500,067/333,970. Incomplete clocks affect 4/6 reported delays. SQL
diagnostics reproduce 414,179/145,060 elapsed-time mismatches with no source
correction. General and neutralized published measures round to 91.33% and
93.64%. No journey reconstruction or commercial stop inference is made.

## M4-G local documentation and graph

From the repository root, after a successful build, run

~~~powershell
.\.venv-dbt\Scripts\python.exe -B scripts/run_dbt.py docs generate --static --no-use-colors
.\.venv-dbt\Scripts\python.exe -B scripts/check_dbt_catalog.py
~~~

Open `dbt/target/static_index.html` in a browser locally. Select
fct_observations and open the lineage graph to inspect its upstream
dependencies. Repeat for fct_national_monthly. The graph shows build
dependencies. Configure BI filters using the separate
[relationship diagram](POWER_BI_CONNECTION.md#relationships).
Keep target and logs ignored. See [release results](M4_RELEASE.md).
