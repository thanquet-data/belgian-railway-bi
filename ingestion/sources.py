"""Infrabel acquisition adapters and consistency checks for paged responses."""

import re
from pathlib import Path
from typing import Callable
from urllib.parse import urlencode

from . import acquire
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
    if full and month != "2025-01":
        raise ValueError("Only January 2025 is approved")
    filters = {"where": f"mois=date'{month}-01'", "limit": 1}
    lookup = {**plan, "source_id": "catalogue", "expected_format": "json",
              "filters": filters, "mode": "filtered_api"}
    catalog = acquire.acquire(lookup, records_url(plan, filters), root, max_bytes=5 * MIB)
    evidence = catalog["acquisition"]
    url = resolve_file(read_json(root / evidence["archive_path"]), month)
    request = {**plan, "catalogue_run_id": evidence["run_id"]}
    if full:
        if not url.endswith("/Data_raw_punctuality_202501.csv"):
            raise ValueError("Unexpected January filename")
        return acquire.acquire(request, url, root, max_bytes=700 * MIB)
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
