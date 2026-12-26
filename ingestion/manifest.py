"""Version 1 manifests separate deterministic plans from transfer evidence."""

import hashlib
import json
import re
from datetime import date


def validate_period(kind: str, value: str) -> None:
    """Require a real calendar period with a strict, zero-padded spelling."""
    monthly = kind == "month"
    expected = "YYYY-MM" if monthly else "YYYY-MM-DD"
    candidate = value + "-01" if monthly else value
    try:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", candidate):
            raise ValueError
        date.fromisoformat(candidate)
    except ValueError:
        raise ValueError(f"--{kind} requires a valid {expected} calendar value") from None


def build_plan(config: dict, source_id: str, kind: str, value: str) -> dict:
    """Describe intent only. No run, file or observation exists at this stage."""
    if source_id not in config["sources"]:
        raise ValueError("Unknown source")
    source = config["sources"][source_id]
    if kind != source["period"]:
        raise ValueError(f"{source_id} requires --{source['period']} instead of --{kind}")
    validate_period(kind, value)

    plan = {
        "source_id": source_id,
        "publisher": "Infrabel",
        "description": source["description"],
        "dataset": source["dataset"],
        "url": source["url"],
        "license": source["license"],
        "frequency": source["frequency"],
        "mode": source["mode"],
        "expected_format": source["format"],
        "contract_status": source["contract"],
        "requested_period": {"kind": kind, "value": value},
        "scope": "full",
        "download": {
            **config["download"],
            "page_size": source.get("page_size"),
            "max_mib": source.get("max_mib"),
        },
    }
    return planned_manifest(plan)


def planned_manifest(plan: dict) -> dict:
    """Fingerprint the effective plan, including any smaller transfer limit."""
    canonical = json.dumps(plan, sort_keys=True, separators=(",", ":"))
    return {
        "manifest_version": 1,
        "status": "planned",
        "plan": plan,
        "plan_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
        "acquisition": None,
    }


def acquired_manifest(plan: dict, evidence: dict) -> dict:
    """Leave record counts and coverage unknown until source validation."""
    document = planned_manifest(plan)
    document["status"] = "acquired"
    document["acquisition"] = {
        **evidence,
        "record_count": None,
        "observed_period": None,
        "validation": "pending",
    }
    return document
