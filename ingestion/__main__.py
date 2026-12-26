"""Plan offline or explicitly fetch one bounded national response."""

import argparse
import json
import sys
import tomllib
from pathlib import Path
from urllib.parse import urlencode

from .config import PROFILES, load_config
from .manifest import build_plan


def main(argv: list[str] | None = None) -> int:
    """Keep JSON on stdout and diagnostics on stderr."""
    parser = argparse.ArgumentParser(
        prog="python -m ingestion", description="Plan offline or fetch a bounded resource.",
        allow_abbrev=False,
    )
    commands = parser.add_subparsers(dest="command", required=True)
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
    commands.add_parser("plan", parents=[common], allow_abbrev=False,
                        help="Print a JSON plan without downloading")
    fetch = commands.add_parser("fetch", parents=[common], allow_abbrev=False,
                                help="Download one national response (other adapters pending)")
    fetch.add_argument("--max-mib", type=int, action="append", required=True,
                       help="Explicit cumulative body limit in MiB")
    args = parser.parse_args(argv)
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
    if args.command == "fetch":
        if len(args.max_mib) != 1 or args.max_mib[0] <= 0:
            parser.error("Specify one positive --max-mib")
        if args.source[0] == "historical":
            parser.error("Historical catalogue resolution is not implemented")
        if args.source[0] != "national":
            parser.error("Paginated acquisition is not implemented for points or daily")
        plan = manifest["plan"]
        cap = plan["download"]["max_mib"]
        if cap is None or args.max_mib[0] > cap:
            parser.error("A configured source cap is required and must be respected")
        # Keep network modules out of the offline command.
        from .acquire import TransferError, acquire
        from http.client import HTTPException

        filters = {"where": f"maand=date'{values[0]}-01'", "limit": 1}
        plan = {**plan, "filters": filters}
        query = urlencode(filters)
        url = ("https://opendata.infrabel.be/api/explore/v2.1/catalog/datasets/"
               f"{plan['dataset']}/records?{query}")
        root = Path(__file__).resolve().parents[1] / "data" / "ingestion"
        try:
            manifest = acquire(plan, url, root, max_bytes=args.max_mib[0] * 1024**2)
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
