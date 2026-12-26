# M3-B | Offline ingestion planner

Run from the repository root with Python 3.13. With the project environment
activated, use the commands below. Otherwise replace `python` with
`.\.venv\Scripts\python.exe` on Windows or `./.venv/bin/python` on Linux.

```powershell
python -m ingestion --help
python -m ingestion plan --help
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
Exit codes: 0 for help or success, 1 for configuration errors and 2 for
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
reader and table finalization. Full acquisition remains in M3-F.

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

Timeouts, retry counts and chunk sizes are future local settings. The 5 MiB
national and point limits reflect the M1 policy. Historical and full daily
budgets remain null pending approval. A null budget never permits unlimited
transfer. Page size applies only to paged API requests.

After a future acquisition, the acquisition object will carry run ID, actual
UTC timestamps, requested filters and ordering, resolved public URLs, offsets,
relative paths, response metadata, byte counts and per-file hashes. Record
observed periods, record counts, contract/parser versions and validation
evidence only when known. A plan alone is never loadable. No fetch, validation
or load subcommand is available in M3-B.
