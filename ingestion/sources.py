"""Infrabel acquisition adapters and consistency checks for paged responses."""

import hashlib
import re
from pathlib import Path
from typing import Callable
from urllib.parse import urlencode

from . import acquire
from .months import approved
from .readers import check_columns, read_json

MIB = 1024**2


def records_url(plan: dict, filters: dict) -> str:
    """Build the public API endpoint using a configured dataset."""
    return ("https://opendata.infrabel.be/api/explore/v2.1/catalog/datasets/"
            f"{plan['dataset']}/records?{urlencode(filters)}")


def envelope(data: dict) -> tuple[int, list[dict]]:
    """Reject malformed API envelopes before consuming any rows."""
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object")
    total, rows = data.get("total_count"), data.get("results")
    if (type(total) is not int or total < 0 or not isinstance(rows, list)
            or len(rows) > total or not all(isinstance(row, dict) for row in rows)):
        raise ValueError("Invalid total_count or results array")
    return total, rows


def national(plan: dict, root: Path, limit: int) -> dict:
    month = plan["requested_period"]["value"]
    filters = {"where": f"maand=date'{month}-01'", "limit": 1}
    return acquire.acquire({**plan, "filters": filters}, records_url(plan, filters),
                           root, max_bytes=limit)


def resolve_file(data: dict, month: str) -> str:
    """Fail closed on ambiguous matches, other periods or unexpected file hosts."""
    total, rows = envelope(data)
    if total != 1 or len(rows) != 1 or rows[0].get("mois") != month:
        raise ValueError("Expected exactly one catalogue entry for the requested month")
    check_columns(list(rows[0]), ["mois", "link_to_data"])
    url = rows[0].get("link_to_data")
    if not isinstance(url, str) or not re.fullmatch(
        r"https://fr\.ftp\.opendatasoft\.com/infrabel/PunctualityHistory/[A-Za-z0-9_-]+\.csv", url
    ):
        raise ValueError("Unexpected historical file link")
    return url


def historical_prefix(plan: dict, root: Path, *, full=False) -> dict:
    """Keep the catalogue and prefix as separate acquisitions with independent caps."""
    month = plan["requested_period"]["value"]
    if full:
        policy = approved(month, "full")
        # New monthly releases must have a verified local prefix before any network call.
        if "legacy_plan" not in policy or len(policy["versions"]) > 1:
            sha = policy["versions"][-1]["prefix"]
            prefix = root.resolve() / "archive/historical" / month / "partial" / (sha + ".csv")
            if (prefix.resolve() != prefix or not prefix.is_file()
                    or prefix.stat().st_size != MIB or hashlib.sha256(prefix.read_bytes()).hexdigest() != sha):
                raise ValueError("Missing or corrupt reviewed monthly prefix")
    filters = {"where": f"mois=date'{month}-01'", "limit": 1}
    lookup = {**plan, "source_id": "catalogue", "expected_format": "json",
              "filters": filters, "mode": "filtered_api"}
    catalog = acquire.acquire(lookup, records_url(plan, filters), root, max_bytes=5 * MIB)
    evidence = catalog["acquisition"]
    url = resolve_file(read_json(root / evidence["archive_path"]), month)
    request = {**plan, "catalogue_run_id": evidence["run_id"]}
    if not url.endswith("/Data_raw_punctuality_" + month.replace("-", "") + ".csv"):
        raise ValueError("Historical filename differs from requested month")
    if full:
        request["expected_version"] = policy["versions"][-1]
        return acquire.acquire(request, url, root, max_bytes=policy["max_mib"] * MIB)
    return acquire.acquire(request, url, root, max_bytes=MIB, prefix_bytes=MIB)


def point_snapshot(get_page: Callable[[dict], dict], page_size: int = 100) -> list[dict]:
    """Read an ordered snapshot via an injected page provider (offline in M3-D)."""
    if type(page_size) is not int or page_size < 1:
        raise ValueError("Invalid page size")
    records = []
    seen = set()
    expected = None
    previous = -1
    while expected is None or len(records) < expected:
        offset = len(records)
        total, page = envelope(get_page({"order_by": "ptcarid asc", "limit": page_size,
                                         "offset": offset}))
        if expected is None:
            expected = total
        if not total or total != expected or len(page) != min(page_size, total - offset):
            raise ValueError(f"Inconsistent point page at offset {offset}")
        for row in page:
            key = row.get("ptcarid")
            if not isinstance(key, str) or not re.fullmatch(r"[0-9]+", key):
                raise ValueError("Unexpected point ID format")
            if key in seen:
                raise ValueError("Repeated point ID")
            # M1 ordered the digit strings numerically. Preserve the actual text.
            if int(key) <= previous:
                raise ValueError("Unstable point ordering")
            seen.add(key)
            previous = int(key)
        records.extend(page)
    return records
