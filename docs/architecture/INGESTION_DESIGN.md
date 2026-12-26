# M3-A | Infrabel ingestion design

**Status: M3-F [first full January load](../profiling/2025_01_HISTORICAL_PROFILE.md) reconciled, publication pending.** [CLI guide](../setup/INGESTION_CLI.md).
The historical adapter resolves a catalogue entry then requests a strict
prefix. The national adapter retrieves one filtered response. Point pagination
uses an injected provider tested against archived M1 pages. Live multi-page
transfer and daily collection are pending. Main requires explicit selection and a separate deployment guard.
See [historical schema evidence](../profiling/HISTORICAL_SCHEMA.md).

## 1. Design decision

Build a local Python 3.13 command-line application with four source readers,
one archive format and one PostgreSQL load protocol. Make one source and
one period the unit of work. Start with replayable local inputs. A failed
period can then be investigated without repeating successful periods.

```mermaid
flowchart TD
    C["CLI: source and period"] --> P["Plan expected inputs"]
    P --> H["Monthly catalogue to CSV"]
    P --> N["National monthly API"]
    P --> O["Operational point snapshot"]
    P --> J["J-1 snapshot in M6"]
    H --> A["Bounded download to temporary files"]
    N --> A
    O --> A
    J --> A
    A --> B["Immutable bytes and JSON manifest"]
    B --> V["Verify hash, source schema and coverage"]
    V -->|valid| T["COPY into raw in one transaction"]
    V -->|invalid| Q["Quarantine and diagnostic report"]
    T -->|checks pass| R["Committed version and current selection"]
    T -->|error| X["Rollback and record failure"]
    R --> D["M4 dbt staging and marts"]
    D --> BI["M5 Power BI"]
    P -.-> L["Run log and expected vs actual status"]
    A -.-> L
    Q -.-> L
    X -.-> L
    R -.-> L
```

## 2. Audit and reuse boundary

| Existing asset | Reuse | Keep separate or change |
| --- | --- | --- |
| [Discovery evidence](../profiling/M1_SUMMARY.md) and [manifest](../profiling/SAMPLE_MANIFEST.md) | 17 checked files, observed schemas, known gaps, integrity baselines | The daily page and 50-point preview are partial. Never promote them to complete batches or combine the preview with the 14 pages. |
| [inspect_samples](../../analysis/inspect_samples.py), [profile_samples](../../analysis/profile_samples.py), [analyze_keys](../../analysis/analyze_keys.py) | Schema comparisons, signed-delay checks, name ambiguity and cardinality tests | Keep as exploratory tools. Fixed paths, 1,359-row assumptions, pandas in memory and sample-specific assertions are unsuitable for new periods. |
| [Lab loader](../../scripts/load_lab.py) and [DDL](../../sql/lab/create_tables.sql) | Verify before loading, parameterize SQL, preserve source position and recheck conflicts | Leave lab unchanged. Replace Markdown parsing, hardcoded counts, single-line secret parsing, whole-file JSON buffers and per-file rescans. Lab keys cannot distinguish a corrected file at the same path. |
| [Compose](../../compose.yaml) and [setup](../setup/LOCAL_DATABASE.md) | PostgreSQL 17.12, loopback, named volume, healthcheck | Apply separate versioned raw SQL on the existing database. Initialization scripts only run on an empty volume. Keep lab intact. Use a scoped loader role and a separate migration owner. |
| [Dependencies](../../requirements.txt) and Git rules | Psycopg 3.3.11 for COPY and transactions, pandas 3.1.2 for exploration, ignored data, logs and local secrets | Begin with standard-library HTTP, CSV, JSON, TOML, hashing, logging and unittest. No scheduler, extra broker, ORM or new dependency required. |
| [Source register](../../DATA_SOURCES.md) and [KPI rules](../../KPI_DICTIONARY.md) | Direct Infrabel URLs, CC0 provenance and measurement definitions | Keep published national measures separate from train calls. No journey reconstruction or cause attribution during ingestion. |

M3-A read-only audit confirmed 100 / 1 / 1,359 lab rows and a healthy service.
The [M2-D evidence](../setup/LAB_DATA_LOAD.md) covers load replay. Wider
SQL/Python reconciliation remains due at the gates below.

## 3. Proposed tree and responsibilities

```text
config/sources.toml                 # public endpoints, cadence, limits, contract IDs
ingestion/
  __init__.py
  __main__.py                       # argparse, exit codes, one run ID
  config.py                         # TOML, environment, period validation
  acquire.py                        # HTTP, streaming, retries and byte budget
  archive.py                        # paths, hashes, atomic manifests
  sources/
    historical.py                   # catalogue lookup and CSV iterator
    national.py                     # month-filtered JSON records
    points.py                       # ordered page set
    daily.py                        # separate J-1 contract, live in M6
  validate.py                       # contract checks, dates and counts
  postgres.py                       # COPY, checks, transaction and version selection
  run.py                            # steps, status and structured logs
sql/raw/001_ingestion.sql           # reviewed versioned DDL
tests/unit/                         # offline, synthetic fixtures
tests/integration/                  # isolated PostgreSQL test database
data/ingestion/                     # ignored local archive, manifests, quarantine
logs/ingestion/                     # ignored per-run JSON Lines
```

Use a root package so `python -m ingestion` works from the repository root
without packaging tools. Add modules only as each step needs them. Keep
the existing `data/raw/` M1 layout frozen.

## 4. Source contracts and configuration

Public TOML holds stable source IDs, permitted HTTPS hosts, endpoint templates,
format, schema version, timeouts, page size and transfer limits. Pass an
explicit period to each run. Reject incomplete or contradictory arguments.
Read connection settings from environment variables or the ignored local
`.env` with documented keys and shell precedence. Update `.env.example`
with placeholders only. Do not log full connection strings or auth headers.

| Source ID | Logical period and grain | Required checks before release |
| --- | --- | --- |
| historical | YYYY-MM, one passenger train call per source record, subject to inspection | Resolve exactly one catalogue link. The catalogue exposes mois and link_to_data only. Confirm file dialect, actual header and event semantics separately. |
| national | YYYY-MM, published monthly aggregate | Verify requested maand, declared dimensions, result count and field set. Expect one match under the current filter. Flag zero or multiple matches. Keep original decimals and neutralized/YTD measures separate. |
| points | UTC snapshot date and capture time, one operational point record | Order by ptcarid, check contiguous offsets, page sizes, stable total, missing and repeated IDs. Compare unique IDs with total. Recheck source revision if available. No assumption of historic validity. |
| daily | Explicit service date YYYY-MM-DD, daily calls | Daily replacement can race retrieval. Check every datdep against the requested date, pagination and revision. If stale, retain evidence and mark unavailable. Never relabel a later snapshot. |

**Historical excerpt gate (M3-D/E).** Before finalizing the historical reader
or historical raw tables, seek approval for a small January 2025 byte range.
Require an explicit cumulative byte cap, identity encoding, HTTP 206 and a
matching Content-Range starting at zero. Close the response immediately if
the server ignores the range or returns inconsistent headers. Never fall back
to a full transfer. Preserve the partial response separately with its range
and hash. Inspect only complete CSV records, accounting for quoted newlines
and a possibly truncated final character or record. Check the header, dialect,
encoding and PTCAR_NO. A prefix cannot establish monthly coverage or keys.
If safe sampling fails, document the blocker, keep the historical reader and
DDL provisional, and continue testing with labelled fixtures. Revisit the
contract on the approved M3-F file. No sampling is authorized by M3-B.

**Historical gate.** January 2025 is the first target. M1 verified a link
and HEAD size of 329,488,802 bytes (314.23 MiB), without reading its contents.
The [verified prefix](../profiling/HISTORICAL_SCHEMA.md) includes the 19 documented fields (including PTCAR_NO) plus THOP1_COD and CIRC_TYP. Parse DDMMMYYYY and variable-width hours on a comparison copy only. Recheck the contract on full acquisition. Daily JSON exhibited 18 fields
without it. Maintain separate versioned field sets and parsing tests. Inspect
BOM, encoding, delimiters, quoting, duplicate headings, order, empty markers
and row widths before accepting the first historical contract. Record a
header fingerprint and compare with both descriptions. Review drift explicitly.
Do not invent an ID, substitute a stop name or borrow the daily parser.

Generate expected service dates from the requested month (31 for January).
After confirming departure-date semantics, report observed, missing and
out-of-period dates separately from events crossing midnight. Presence of
each date alone cannot establish completeness. A partial batch stays outside
the current view pending review. Keep missing real events, signed delays and
the unexplained +50 second differences unchanged.

## 5. Acquisition, recovery and traceability

1. Plan source/period, expected files or pages and budget. Default to offline
   planning. Require explicit permission before acquiring January. Recheck
   catalogue, length and free space for archive, database, indexes and WAL.
   A CSV size alone does not predict PostgreSQL footprint. Require a positive
   byte cap even when Content-Length is absent.
2. Stream an identity-encoded response into a unique same-disk `.part` file
   in 1 MiB blocks. Count actual bytes and update SHA-256 incrementally.
   Check allowed redirect hosts, status, content signatures, declared length
   and cumulative transfer budget across pages and attempts. Reject HTML
   error bodies. Stop on truncation or exhaustion. Keep partial files outside
   the loadable archive.
3. Proposed defaults: 30 s socket timeout, 30 min batch deadline, three
   attempts total with 2 s then 4 s backoff and jitter. Respect Retry-After
   within the deadline for 429 or 503. Retry transient timeouts, connection
   interruptions and selected 5xx only. Mark missing publications separately
   from access errors. Never retry a schema mismatch blindly.
4. Restart an interrupted file from zero only within the remaining budget.
   Prefer this over Range reconstruction until reliable validators and 206
   handling justify extra code. Restart an inconsistent page set as a unit.
   Reuse a complete verified archive for database retries without network.
5. Finalize by atomic rename on the same filesystem under
   `data/ingestion/archive/<source>/<period>/<sha256>.<ext>`. Never overwrite
   earlier content. Verify an existing digest path before reuse. Store a JSON
   acquisition manifest per run using a temporary file and atomic rename.
   Publish it only after every part is present. A crash may leave orphan files.
   Ignore them until verified and reconciled. Preserve failed material in an
   ignored quarantine area with a reason and run ID. No automatic deletion.

**Manifest v1.** Include run ID, source, requested period, scope (full/sample),
UTC start/end, license and publisher, sanitized catalogue and final URLs,
filters, ordering, offsets, relative paths, HTTP status, ETag/Last-Modified
when present, expected and actual bytes, SHA-256 per part, advertised and
observed counts, date coverage, contract/parser versions and validation
report path. Unknown values stay null. Keep acquisition facts immutable.
Store later validation and load outcomes as separate events. Markdown is for
human review. JSON is the replay input.

## 6. PostgreSQL raw and replay

The [pilot guide](../setup/RAW_LOAD.md) records the implemented schema,
role, measurements and SQL reconciliation. M3-E uses railway_ingestion_test
only. Scope participates in version identity. Explicit --publish selects a
full version inside the load transaction. The CSV prefix stays inactive.

- `ingestion_run`: one attempt, timestamps, requested source/period, status,
  error category, retry count, counters and optional batch ID.
- `batch` and `batch_file`: a unique source/period/content version plus
  ordered parts, file hashes, paths, counts and contract version. Fingerprint
  the ordered part numbers and hashes. Exclude timestamps, paths and run ID.
- `historical_calls`, `national_monthly`, `operational_points` (daily deferred to M6):
  separate grains with batch ID, part number, one-based logical record position
  and payload. Use JSONB for API objects and 21 explicit text columns for
  the observed CSV contract. Keep original bytes for exact replay. Distinguish
  null, absent, empty and zero. Read numeric JSON without float rounding.
  Recheck full-file compatibility before committing to a full month.
- `current_batch`: one approved batch per source/period. Expose current
  records via views so a revised month cannot inflate downstream totals.

Record the attempt separately before opening the load transaction. Verify
manifest and hashes, then stream parsed records with Psycopg COPY into a
session-local temporary table. Count logical records rather than physical
CSV lines. Require parsed = accepted + rejected, accepted = copied = stored
and no unresolved rejects for publication. Report file, record position if
known, field and reason in a local reject report. Stop on structural errors
where record boundaries are uncertain. Roll back the batch on any failure.
Keep diagnostic information outside the rolled-back transaction.

Enforce uniqueness on batch identity and on (batch ID, part, record position).
Serialize competing loads for a source/period within PostgreSQL. Recheck
identity inside the lock. A verified replay checks counts and file hashes
and inserts zero records. Retain true source repeats. No train number,
point name or candidate journey key becomes a uniqueness constraint.
A changed digest for the same period creates a pending revision. Review
whether the source changed or pages were reordered before atomically switching
the current pointer. Keep the previous version accessible. Parser changes
require explicit revalidation and a reviewed migration, never silent replacement.

Commit records, counts, selection and success state together. If the process
dies, reconcile unfinished attempts against committed batches before retrying.
Keep failed or incomplete runs visible and the previous selection unchanged.
Never union historical and J-1 stops blindly. Proposed M4 precedence: use
a validated historical month where available, clearly label provisional
daily coverage elsewhere and check overlap by service date.

## 7. Operations and proposed commands

Emit one JSON log event per step with UTC time, run ID, source, period, stage,
elapsed time, bytes, rows, attempt and error code. No raw payloads or secrets.
Report expected periods without successful batches, partial coverage and stale
attempts. Exit zero for success or verified replay and nonzero for missing
inputs, rejected contracts, network or database errors. A dry plan never
contacts the network or database.

Plan, national fetch, validate, pilot load and status are implemented. Historical fetch requires either the prefix flag or the January-only full transfer option. Network calls require
separate approval. Other lines are design examples.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m ingestion plan --source historical --month 2025-01
& $py -m ingestion fetch --source historical --month 2025-01 --max-mib <approved-budget>
& $py -m ingestion fetch --source national --month 2025-01 --max-mib 5
& $py -m ingestion fetch --source points --snapshot <UTC-date> --max-mib 5
& $py -m ingestion validate --manifest <path>
& $py -m ingestion load --manifest <path>
& $py -m ingestion status --source historical --month 2025-01
# M6 only
& $py -m ingestion fetch --source daily --date <service-date> --max-mib <approved-budget>
```

## 8. Proposed M3 delivery gates

| Step | Scope | Acceptance evidence |
| --- | --- | --- |
| M3-B | Offline CLI, config, manifest and contracts | Valid plans for four sources, invalid period rejected, deterministic fingerprint, no secret output or network. Historical contract explicitly provisional. |
| M3-C | Local archive and bounded HTTP client | Simulated responses cover timeout, 429, 404, interrupted and oversized bodies, ranges and archive hash mismatch. Pagination drift remains an open test at the future multi-page adapter gate. |
| M3-D | Readers and validation | Apply the excerpt gate above or document deferral. Reproduce M1 counts offline, distinguish preview from full snapshot, test synthetic CSV dialect, multiline records, nulls, duplicate headers and schema changes. Reject incompatible source contracts. |
| M3-E | PostgreSQL raw pilot and transaction tests | Keep historical DDL provisional until real CSV review. Approved isolated test database, independent row and hash checks, second load adds zero, concurrent replay safe, forced COPY failure rolls back, previous revision preserved, lab untouched. |
| M3-F | First authorized historical acquisition and comparison | Separate budget approval before transfer. Document actual January header, dialect, PTCAR, day coverage and resource use. Review contract before release. Validate monthly statistics and point snapshot separately. Local pilot before full COPY. Block publication if historical evidence is insufficient. |
| M3-G | End-to-end replay, SQL/Python checks and runbook | Reproduce from archived bytes without HTTP, reconcile files, counts, dates, missingness, negative delays and anomalies with independent SQL. Exercise recovery and revision selection. Record commands, timings, disk use, gaps and evidence for M4. |

Use explicitly labelled synthetic fixtures for unit tests. Use the small local
M1 files for acceptance checks outside Git. Integration tests require an
isolated target and must refuse the lab database. No tests or services are
created by this design document.

## 9. Alternatives, risks and downstream boundaries

| Risk or decision | Recommendation and alternative |
| --- | --- |
| Large CSV and database expansion | Measure peak memory, disk, WAL and load duration. Retain streaming COPY and explicit CSV text fields. Whole-file pandas stays exploratory. |
| API pages change or disappear | Preserve exact pages with order and totals. No guaranteed atomic snapshot. Prefer a bounded single export if consistency cannot be established. Mark gaps instead of inventing records. |
| Revisions and source overlap | Keep versions with one active selection. Avoid delete-and-reload and unreviewed content deduplication. Confirm promotion and daily precedence policies before use. |
| Operational complexity | A single CLI and PostgreSQL cover local needs. Reconsider an orchestrator only if scheduling dependencies warrant one. Decide retention, backup destination and restore tests before scaling. |
| Permissions and availability | Confirm least-privilege roles, transfer budgets and fallback for missing January files. A Docker volume alone cannot restore lost archives. |

**M4:** dbt will declare current raw views as sources, type and test staging
models, validate point mappings and join cardinality, and compare SQL results
with Python. Keep separate fact grains. **M5:** reconcile report KPIs on
matching populations. **M6:** GitHub Actions can run offline tests against
synthetic inputs and an ephemeral PostgreSQL service. A hosted runner cannot
rely on the local volume or reach the local database by default. Decide
persistent storage and execution location before scheduling daily acquisition.
Keep J-1 live capture and any deployment outside M3.
