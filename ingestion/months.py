"""Separate operational authorization from source metadata and publication."""
import re
import tomllib
from pathlib import Path

from .manifest import validate_period

CONFIG = Path(__file__).resolve().parents[1] / "config/months.toml"


def reviewed_header(month: str) -> int:
    """Only opt in to the extra field for an explicitly reviewed period."""
    with CONFIG.open("rb") as stream:
        width = tomllib.load(stream)["months"].get(month, {}).get("columns", 21)
    if width not in (21, 22):
        raise ValueError("Unsupported historical contract")
    return width


def approved(month: str, action: str, *, archive_sha: str = "") -> dict:
    validate_period("month", month)
    with CONFIG.open("rb") as stream:
        policy = tomllib.load(stream)["months"].get(month)
    if action == "verify" and policy:
        # A local replay after the network gate closes must match a pinned archive.
        pinned = policy.get("archived_sha256", [])
        if policy.get("full") is not True and not (
            isinstance(pinned, list) and re.fullmatch("[a-f0-9]{64}", archive_sha)
            and archive_sha in pinned
        ):
            raise ValueError(f"Unrecognized offline archive for {month}")
    elif action not in ("full", "load") or not policy or policy.get(action) is not True:
        raise ValueError(f"{action} not approved for {month}")
    cap = policy.get("max_mib")
    versions = policy.get("versions")
    if type(cap) is not int or not 1 <= cap <= 700 or not isinstance(versions, list) or not versions:
        raise ValueError("Invalid monthly budget or evidence")
    for item in versions:
        if (not isinstance(item,dict) or type(item.get("size")) is not int
                or not 1048576 < item["size"] <= cap * 1048576
                or not isinstance(item.get("prefix"),str)
                or not re.fullmatch("[0-9a-f]{64}", item.get("prefix", ""))):
            raise ValueError("Missing or invalid reviewed size and prefix")
    return policy
