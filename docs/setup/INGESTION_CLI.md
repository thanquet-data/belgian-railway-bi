# Ingestion CLI | Plans, bounded acquisition, validation and raw loading

For additional months see [monthly release gates](MULTI_MONTH.md).
For the original release see [M3 operations](M3_OPERATIONS.md).
For M3-F see the [January run and commands](../profiling/2025_01_HISTORICAL_PROFILE.md).
The default load and status target remains test. Only --target main selects
railway_bi. All main publication requires a reviewed migration. The authorized
full transfer has already run. Do not repeat without a new budget.

See the [M3-E PostgreSQL guide](RAW_LOAD.md) for load, status, explicit
publication, failure recovery and the read-only pilot reconciliation.

Run from the repository root with Python 3.13. With the project environment
activated, use the commands below. Otherwise replace `python` with
`.\.venv\Scripts\python.exe` on Windows or `./.venv/bin/python` on Linux.

```powershell
python -m ingestion --help
python -m ingestion plan --help
python -m ingestion fetch --help
python -m ingestion plan --source historical --month 2025-01
python -m ingestion plan --source national --month 2025-01
python -m ingestion plan --source points --snapshot 2026-12-26
python -m ingestion plan --source daily --date 2026-12-25
python -m unittest discover -s tests/unit -v
```

All four plans print one JSON document to standard output. The planner
does not save a manifest, open a network connection, read credentials,
inspect raw files or contact PostgreSQL. Dates in examples are requests.
The daily API replaces records and cannot be assumed to provide past dates.
A snapshot date labels intended UTC capture, not historical validity.

Use exactly one source and one compatible period. Months require YYYY-MM.
Dates require YYYY-MM-DD. Calendar validation does not assert availability.
For example, `plan --source daily --month 2025-01` fails with exit code 2.
Exit codes: 0 for help or success, 1 for configuration or transfer errors and 2 for
invalid arguments. Diagnostics go to standard error.

## Modules and public configuration

- [CLI](../../ingestion/__main__.py) parses arguments with argparse.
- [Configuration](../../ingestion/config.py) reads [sources.toml](../../config/sources.toml)
  with tomllib from a path relative to the package. Source table names are IDs.
  Public dataset URLs must match the configured Infrabel dataset slug.
  Only public metadata belongs here. Never put credentials in the TOML file.
- [Manifest](../../ingestion/manifest.py) checks calendar values and produces
  reproducible JSON. [Tests](../../tests/unit/test_planning.py) cover the CLI,
  configuration, calendar, fingerprint and guarded offline execution.

The [source register](../../DATA_SOURCES.md) records the M1 evidence.
Confirmed means the JSON structure was observed on M1 inputs. Future responses
still need validation. The historical catalogue is distinct from the CSV.
The CSV contract stays provisional until a real header has been reviewed.
The [excerpt gate](../architecture/INGESTION_DESIGN.md) applies before historical
reader and table finalization. The full January acquisition ran in M3-F.

## Manifest v1

| Key | Meaning at planning time |
| --- | --- |
| manifest_version | Integer 1, the document format version |
| status | planned |
| plan | Source ID, publisher, description, dataset, public URL, license, cadence, mode, expected format, contract status, requested period, scope and download policy |
| plan_sha256 | SHA-256 of the plan object alone using Python JSON with sorted keys, compact separators, ASCII escaping and UTF-8 bytes |
| acquisition | JSON null until actual acquisition evidence exists |

The historical example returns period kind `month`, value `2025-01`, format
`csv`, contract `provisional` and `acquisition: null`. Scope `full` describes
the eventual target only. The plan fingerprint changes with planning inputs.
It cannot establish file integrity, batch identity or download approval.

Timeouts, retry counts and chunk sizes are local settings. The 5 MiB
national and point limits reflect the M1 policy. Historical and full daily
budgets remain null pending approval. A null budget never permits unlimited
transfer. Page size applies only to paged API requests.

## M3-D | Validate offline

Run from the root with the archived M1 inputs in place.

```powershell
python -m ingestion validate --m1
python -m ingestion validate --manifest data/ingestion/manifests/<run_id>.json
```

Replace the placeholder with a real manifest filename. The first command
checks the 17 original hashes, initial sample contracts and the ordered
14-page point reference. The second checks a local acquisition manifest,
plan fingerprint, period, HTTP scope, path, size, hash and content. For a
January 2025 national response it compares records and raw bytes independently
with M1. Historical ID diagnostics use exact text matches to M1. Both comparisons
require the original M1 archives. No command edits them.

JSON reports go to stdout. Exit 0 means the requested check ran successfully.
Inspect status: partial is an excerpt with complete_batch=false, checked means
the specified checks passed, blocked exits 1. CLI argument errors exit 2.
Source validation does not promote a database batch. Acquisition manifests
remain immutable. Capture the output separately if a persistent report is needed.

The [source adapters](../../ingestion/sources.py) handle catalogue selection,
national filtering and point pagination. [Readers](../../ingestion/readers.py)
define field contracts. [Validation](../../ingestion/validate.py) distinguishes
schema and period errors from descriptive missing values or delay differences.
See [CSV limitations](../profiling/HISTORICAL_SCHEMA.md).

### Replay the December 26 acquisition checks locally

From the repository root, with the three local manifests present, run

```powershell
Get-ChildItem data/ingestion/manifests/*.json | ForEach-Object {
    .\.venv\Scripts\python.exe -B -m ingestion validate --manifest $_.FullName
}
```

The [run ledger](../profiling/HISTORICAL_SCHEMA.md) identifies the three runs.
Expect checked for the national record and catalogue and partial for the CSV.
Replaying validation consumes no network budget.

## M3-D | Bounded fetch

The following example performs a **real network request** if executed.
Use it only after acquisition approval. M3-C tests used synthetic responses
exclusively. The help and planning commands above remain offline.

```powershell
python -m ingestion fetch --source national --month 2025-01 --max-mib 5
python -m ingestion fetch --source historical --month 2025-01 --prefix-only --max-mib 1
```

The CLI constructs the official API endpoint from the configured dataset
and filters by reporting month with limit 1. It accepts no URL argument.
Specify one positive integer budget in MiB (1 MiB = 1,048,576 bytes),
at most the configured national cap. The historical command first archives
the catalogue with a separate 5 MiB cap. Exactly one matching month and
an allowed CSV path are required. The prefix has its own 1 MiB cumulative
cap. Its plan links to the catalogue run ID. A failure never triggers
a full CSV request. Repeating either command starts a new budget, so
obtain authorization before any repeat. Live points and daily fetch exit
with code 2. Daily live capture remains in M6.

### Transfer policy

[acquire.py](../../ingestion/acquire.py) uses standard verified HTTPS and
requests identity encoding. Each redirect is checked before connecting.
Only opendata.infrabel.be and fr.ftp.opendatasoft.com are allowed, with
no user information or explicit port. Maximum three redirects per attempt.
Redirect, error and rejected Range bodies are closed without application reads.

- Stream into a unique .part file in blocks of at most 1 MiB by default.
  Hash bytes while writing. Reject invalid or oversized Content-Length,
  conflicting framing, HTML content type, unexpected compression and empty
  bodies. Compare declared and actual length where available.
- Count response body bytes read by the application across all attempts.
  Headers, TLS overhead and socket buffering are outside this counter.
  Unknown-length transfers must reach EOF below the cap. At the exact cap
  the reader refuses to probe one byte further. For close-delimited bodies,
  EOF alone cannot prove upstream completeness.
- Restart at zero after temporary connection failures, timeouts, detectable
  truncation, HTTP 408, 429, 500, 502, 503 or 504. Defaults are three
  attempts with 2 then 4 seconds plus jitter. Honor longer Retry-After
  values in seconds or HTTP date form. Abort if waiting would consume the
  deadline. Other statuses, certificate failures and policy violations stop.
- Use a 30-second socket timeout and 1,800-second monotonic transfer budget
  by default. A timer interrupts connected sockets. DNS resolution and local
  filesystem operations can still delay process return. No partial resume.
- Internal prefix requests require 206, exact bytes 0 through N-1 and a
  numeric total larger than N. Check Content-Length when present and actual
  body length. HTTP 200 on a prefix request stops immediately. Prefixes use
  a separate partial directory. Only historical --prefix-only exposes it.

### Publication and recovery

[archive.py](../../ingestion/archive.py) uses the ignored local root
`data/ingestion/`. Relative paths below are resolved against that root.

```text
archive/<source>/<period>/<full-or-partial>/<sha256>.<format>
manifests/<run_id>.json
```

The destination filesystem must support hard links (for example NTFS).
Creating a link to a closed temporary file publishes its bytes atomically
without overwriting an existing path. Existing contents must match the
expected hash before reuse. Different bytes create a new path. This is
application-level immutability on a trusted local filesystem. Do not edit
the files manually. Temporary names are removed on normal success or
exception. A process crash can leave a .part file. A manifest write failure
can leave a complete but unreferenced archive. Ignore both during replay.

Each successful call prints and saves one v1 document with status
`acquired`. The effective plan includes the byte cap, optional prefix
length, scope and national filters. The acquisition object contains a run
ID, UTC start/end, elapsed seconds, final URL without query parameters,
HTTP status, length and range headers, archive path, SHA-256, attempts,
final size and cumulative body bytes. Full means a complete HTTP response
under the requested filter. It does not certify the number of records or
period coverage. Both remain null in the acquisition manifest. Run validate separately.
No failed attempt produces a success manifest. Failures go to stderr.

[Synthetic tests](../../tests/unit/test_acquisition.py) use temporary roots
and simulated HTTPS connections with Python's HTTP response parser. The
live TLS handshake, source availability, pagination consistency and real
January CSV range support remain unverified in M3-C.
