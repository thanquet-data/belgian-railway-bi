"""Plan, acquire bounded resources or validate local archives."""

import argparse
import json
import sys
import tomllib
from pathlib import Path

from .config import PROFILES, load_config
from .manifest import build_plan
from .months import approved


def database_command(args, plan=None):
    """Keep SQL diagnostics and connection details out of console output."""
    import psycopg
    from .database import connect
    from .inputs import verified_input, m1_snapshot, check_publication
    from .load import load, status

    try:
        if args.command == "load":
            batch = m1_snapshot() if args.m1_points else verified_input(args.manifest)
            check_publication(batch, args.publish)
            with connect(target=args.target) as db:
                result = load(db, batch, args.publish, target=args.target)
        else:
            with connect(target=args.target) as db:
                result = status(db, plan["source_id"], plan["requested_period"]["value"], target=args.target)
        print(json.dumps(result, default=str, indent=2))
        return 0
    except psycopg.Error as error:
        print(f"Pilot database error: {type(error).__name__} {error.sqlstate}", file=sys.stderr)
    except (ValueError, RuntimeError, OSError, KeyError) as error:
        print(f"Pilot input or load failure: {error}", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    """Keep JSON on stdout and diagnostics on stderr."""
    parser = argparse.ArgumentParser(
        prog="python -m ingestion", description="Plan offline or fetch a bounded resource.",
        allow_abbrev=False,
    )
    commands = parser.add_subparsers(dest="command", required=True)
    loader = commands.add_parser("load", help="Load verified pilot data", allow_abbrev=False)
    loader.add_argument("--target", choices=["main","test"], default="test")
    choice = loader.add_mutually_exclusive_group(required=True)
    choice.add_argument("--manifest", type=Path)
    choice.add_argument("--m1-points", action="store_true")
    loader.add_argument("--publish", action="store_true", help="Select this full version")
    validate = commands.add_parser("validate", help="Check archived data offline", allow_abbrev=False)
    inputs = validate.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--manifest", type=Path, help="Local v1 acquisition manifest path")
    inputs.add_argument("--m1", action="store_true", help="Check the original M1 JSON archives")
    common = argparse.ArgumentParser(add_help=False)
    # Collect repeats to reject conflicting values instead of silently using the last.
    common.add_argument("--source", choices=PROFILES, required=True, action="append")
    periods = common.add_mutually_exclusive_group(required=True)
    periods.add_argument("--month", metavar="YYYY-MM", action="append",
                         help="Historical or national month")
    periods.add_argument("--snapshot", metavar="YYYY-MM-DD", action="append",
                         help="Operational points capture date (UTC)")
    periods.add_argument("--date", metavar="YYYY-MM-DD", action="append",
                         help="Daily J-1 service date")
    status_cmd = commands.add_parser("status", parents=[common], allow_abbrev=False, help="List pilot attempts")
    commands.add_parser("plan", parents=[common], allow_abbrev=False,
                        help="Print a JSON plan without downloading")
    status_cmd.add_argument("--target", choices=["main","test"], default="test")
    fetch = commands.add_parser("fetch", parents=[common], allow_abbrev=False,
                                help="National response or bounded historical acquisition")
    fetch.add_argument("--full", action="store_true", help="Reviewed month and exact cap from config/months.toml")
    fetch.add_argument("--prefix-only", action="store_true",
                       help="Historical only: 5 MiB catalogue and 1 MiB CSV prefix")
    fetch.add_argument("--max-mib", type=int, action="append", required=True,
                       help="Explicit cumulative body limit in MiB")
    args = parser.parse_args(argv)
    if args.command == "load":
        return database_command(args)
    if args.command == "validate":
        from .validate import validate_manifest, validate_m1

        try:
            report = validate_m1() if args.m1 else validate_manifest(args.manifest)
        except (OSError, ValueError, KeyError, TypeError) as error:
            report = {"status": "blocked", "error": str(error)}
        print(json.dumps(report, indent=2))
        return int(report["status"] == "blocked")
    kind = next(k for k in ("month", "snapshot", "date") if getattr(args, k))
    values = getattr(args, kind)
    if len(args.source) != 1 or len(values) != 1:
        parser.error("Specify the source and period exactly once")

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
        parser.error(str(error))
    if args.command == "status":
        return database_command(args, manifest["plan"])
    if args.command == "fetch":
        if len(args.max_mib) != 1 or args.max_mib[0] <= 0:
            parser.error("Specify one positive --max-mib")
        plan = manifest["plan"]
        historical = plan["source_id"] == "historical"
        if plan["source_id"] not in ("historical", "national"):
            parser.error("Live points and daily acquisition are disabled")
        if args.full:
            if not historical or args.prefix_only:
                parser.error("Use --full only for a reviewed historical month")
            try:
                cap = approved(values[0], "full")["max_mib"]
            except (OSError, ValueError, KeyError) as error:
                parser.error(str(error))
            if args.max_mib != [cap]:
                parser.error(f"Approved full transfer requires --max-mib {cap}")
        elif historical != args.prefix_only or (historical and args.max_mib != [1]):
            parser.error("Historical fetch requires --prefix-only --max-mib 1 (catalogue: 5 MiB)")
        cap = plan["download"]["max_mib"]
        if not historical and (cap is None or args.max_mib[0] > cap):
            parser.error("A configured source cap is required and must be respected")
        # Keep network modules out of the offline command.
        from .acquire import TransferError
        from .sources import historical_prefix, national
        from http.client import HTTPException

        root = Path(__file__).resolve().parents[1] / "data" / "ingestion"
        try:
            if historical:
                manifest = historical_prefix(plan, root, full=args.full)
            else:
                manifest = national(plan, root, args.max_mib[0] * 1024**2)
        except TransferError as error:
            print(f"Transfer failed: {error}", file=sys.stderr)
            return 1
        except (OSError, HTTPException, ValueError) as error:
            print(f"Acquisition failed ({type(error).__name__}). Check storage and response.",
                  file=sys.stderr)
            return 1
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
