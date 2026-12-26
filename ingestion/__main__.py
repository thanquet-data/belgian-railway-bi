"""Command-line entry point for offline ingestion planning."""

import argparse
import json
import sys
import tomllib

from .config import PROFILES, load_config
from .manifest import build_plan


def main(argv: list[str] | None = None) -> int:
    """Print one JSON plan to stdout, keeping diagnostics on stderr."""
    parser = argparse.ArgumentParser(
        prog="python -m ingestion", description="Plan local Infrabel ingestion offline.",
        allow_abbrev=False,
    )
    commands = parser.add_subparsers(required=True)
    plan = commands.add_parser("plan", help="Print a JSON plan without downloading",
                               allow_abbrev=False)
    # Collect repeats to reject conflicting values instead of silently using the last.
    plan.add_argument("--source", choices=PROFILES, required=True, action="append")
    periods = plan.add_mutually_exclusive_group(required=True)
    periods.add_argument("--month", metavar="YYYY-MM", action="append",
                         help="Historical or national month")
    periods.add_argument("--snapshot", metavar="YYYY-MM-DD", action="append",
                         help="Operational points capture date (UTC)")
    periods.add_argument("--date", metavar="YYYY-MM-DD", action="append",
                         help="Daily J-1 service date")
    args = parser.parse_args(argv)
    kind = next(k for k in ("month", "snapshot", "date") if getattr(args, k))
    values = getattr(args, kind)
    if len(args.source) != 1 or len(values) != 1:
        plan.error("Specify the source and period exactly once")

    try:
        config = load_config()
    except (OSError, tomllib.TOMLDecodeError, UnicodeError):
        print("Cannot read config/sources.toml. Check the file and TOML syntax.", file=sys.stderr)
        return 1
    except ValueError as error:
        print(f"Invalid config/sources.toml: {error}", file=sys.stderr)
        return 1
    try:
        manifest = build_plan(config, args.source[0], kind, values[0])
    except ValueError as error:
        plan.error(str(error))
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
