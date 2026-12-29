"""Offline M3-D checks. Validation never updates an acquisition manifest."""

import calendar
import hashlib
import re
from collections import Counter
from datetime import date, datetime, time
from decimal import Decimal
from pathlib import Path

from .config import load_config
from .months import approved
from .manifest import planned_manifest, validate_period
from .readers import DAILY, NATIONAL, POINTS, check_columns, csv_records, read_json
from .sources import envelope, point_snapshot, resolve_file

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / "data/ingestion"
CONTRACTS = {"national": NATIONAL, "points": POINTS, "daily": DAILY}


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def m1_files() -> dict[str, Path]:
    """Verify the fixed M1 archive using the original Markdown manifest."""
    manifest = (ROOT / "docs/profiling/SAMPLE_MANIFEST.md").read_text("utf8")
    hashes = dict(re.findall(r"`(data/raw/[^\n]+\.json)`\n- `([a-f0-9]{64})`", manifest))
    for name, value in re.findall(r"^\| (\d{4}\.json) .*?`([a-f0-9]{64})`", manifest, re.M):
        hashes["data/raw/operational_points/full_20261226/" + name] = value
    files = {}
    for name, value in hashes.items():
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT / "data/raw") or digest(path) != value:
            raise ValueError(f"M1 integrity check failed: {name}")
        files[name] = path
    if len(files) != 17:
        raise ValueError("Incomplete M1 inventory")
    return files


def m1_points(files: dict) -> list[dict]:
    """The snapshot is a reference for comparison, without historical validity."""
    def page(params: dict) -> dict:
        name = f"data/raw/operational_points/full_20261226/{params['offset']:04}.json"
        return read_json(files[name])

    return point_snapshot(page)


def event_checks(row: dict, findings: Counter) -> None:
    """Compare reported and clock delays when all event inputs are available."""
    for event in ("arr", "dep"):
        delay = row[f"delay_{event}"]
        if delay is None or delay == "":
            continue
        seconds = int(delay)
        if seconds < 0:
            findings[f"negative_delay_{event}"] += 1
        parts = [row[f"{kind}_{field}_{event}"] for kind in ("real", "planned")
                 for field in ("date", "time")]
        if all(parts):
            real = datetime.fromisoformat(f"{parts[0]}T{parts[1]}")
            planned = datetime.fromisoformat(f"{parts[2]}T{parts[3]}")
            gap = seconds - (real - planned).total_seconds()
            if gap:
                findings[f"delay_{event}_mismatch"] += 1
                if gap == 50:
                    findings[f"delay_{event}_plus_50s"] += 1


def json_profile(source: str, rows: list[dict], period: str) -> dict:
    """Check all JSON record keys, types and applicable periods."""
    if not rows or (source == "national" and len(rows) != 1):
        raise ValueError("Unexpected JSON row count")
    missing = Counter()
    findings = Counter()
    dates = set()
    for row in rows:
        check_columns(list(row), CONTRACTS[source])
        for key, value in row.items():
            if value is None or value == "":
                missing[key] += 1
                continue
            expected = (str,)
            if source == "national" and key not in ("jaar", "maand"):
                expected = (int, Decimal) if key.startswith("regelmaat") else (int,)
            if source == "daily" and key.startswith("delay_"):
                expected = (int,)
            if key in ("geo_point_2d", "geo_shape"):
                expected = (dict,)
            if type(value) not in expected:
                raise ValueError(f"Incompatible type for {key}")
        if source == "national":
            if row["maand"] != period or row["jaar"] != period[:4]:
                raise ValueError("Wrong reporting month")
            dates.add(row["maand"])
            if row["tel"] and all(row[k] not in (None, "") for k in ("reg", "regelmaat")):
                rate = Decimal(100) * row["reg"] / row["tel"]
                if round(rate, 2) != round(row["regelmaat"], 2):
                    findings["national_rate_mismatch"] += 1
        if source == "daily":
            if row["datdep"] != period:
                raise ValueError("Wrong service date")
            dates.add(row["datdep"])
            event_checks(row, findings)
    return {"complete_records": len(rows), "observed_periods": sorted(dates) or None,
            "missing": dict(missing), "columns": len(CONTRACTS[source]),
            "anomalies": dict(findings)}


def validate_m1() -> dict:
    files = m1_files()
    report = {"report_version": 1, "manifest": "docs/profiling/SAMPLE_MANIFEST.md",
              "verified_files": len(files)}
    for source, folder, period, count in [
        ("daily", "daily_punctuality", "2026-12-25", 100),
        ("national", "monthly_punctuality", "2025-01", 1),
        ("points", "operational_points", "2026-12-26", 50),
    ]:
        path = files[f"data/raw/{folder}/sample_20261226.json"]
        total, rows = envelope(read_json(path))
        if len(rows) != count:
            raise ValueError("M1 sample count changed")
        report[source] = {**json_profile(source, rows, period), "api_total": total,
                          "scope": "partial" if total > count else "full"}
    points = m1_points(files)
    report["points_snapshot"] = json_profile("points", points, "2026-12-26")
    report["status"] = "checked"
    return report


def historical_date(value: str) -> str:
    """Return an ISO comparison value without relying on the machine locale."""
    months = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
    if re.fullmatch(r"[0-9]{2}[A-Z]{3}[0-9]{4}", value) and value[2:5] in months:
        return date(int(value[5:]), months.index(value[2:5]) + 1, int(value[:2])).isoformat()
    raise ValueError("Expected historical date DDMMMYYYY")


def historical_profile(path: Path, month: str, partial: bool, point_ids: set[str] | dict) -> dict:
    """Count complete logical records and retain bounded diagnostics on rejects."""
    info = {}
    missing, anomalies, dates = Counter(), Counter(), Counter()
    ids, unmatched = set(), set()
    trains, codes, types, zeros = set(), Counter(), Counter(), Counter()
    name_matches = located = 0
    complete = rejected = matched = 0
    examples = []
    op_codes = Counter()
    for values in csv_records(path, partial, info, month):
        complete += 1
        columns = info["columns"]
        try:
            if len(values) != len(columns):
                raise ValueError("wrong field count")
            row = dict(zip(columns, values))
            for key, value in row.items():
                if value == "":
                    missing[key] += 1
            day = historical_date(row["DATDEP"])
            dates[day] += 1
            if not day.startswith(month + "-"):
                raise ValueError("outside requested month")
            comparison = {key.lower(): value for key, value in row.items()}
            for key, value in row.items():
                if not value:
                    continue
                if "_DATE_" in key:
                    comparison[key.lower()] = historical_date(value)
                elif "_TIME_" in key:
                    if not re.fullmatch(r"[0-9]{1,2}:[0-9]{2}:[0-9]{2}", value):
                        raise ValueError("Expected H:MM:SS or HH:MM:SS")
                    comparison[key.lower()] = time.fromisoformat(value.zfill(8)).isoformat()
                elif key.startswith("DELAY_"):
                    if not re.fullmatch(r"[+-]?[0-9]+", value):
                        raise ValueError("Expected signed delay seconds")
            event_checks(comparison, anomalies)
        except ValueError as error:
            rejected += 1
            if len(examples) < 10:
                examples.append({"position": complete, "reason": str(error)})
            continue
        if not partial:
            if row["TRAIN_NO"]:
                trains.add(row["TRAIN_NO"])
            codes[row["THOP1_COD"]] += 1
            types[row["CIRC_TYP"]] += 1
            if "OP1_COD" in row:
                op_codes[row["OP1_COD"]] += 1
            for event in ("ARR", "DEP"):
                delay = row["DELAY_" + event]
                if delay and int(delay) == 0:
                    zeros[event] += 1
        key = row["PTCAR_NO"]
        if key:
            ids.add(key)
            if key in point_ids:
                matched += 1
                if not partial and isinstance(point_ids, dict):
                    point = point_ids[key]
                    name_matches += point["longnamedutch"] == row["PTCAR_LG_NM_NL"]
                    geo = point["geo_point_2d"]
                    located += int(bool(geo and geo.get("lat") is not None and geo.get("lon") is not None))
            else:
                unmatched.add(key)
    if not complete:
        raise ValueError("No complete CSV records")
    year, number = map(int, month.split("-"))
    expected = {f"{month}-{day:02d}" for day in range(1, calendar.monthrange(year, number)[1]+1)}
    gaps = sorted(expected - dates.keys())
    return {
        **({} if partial else {"monthly": {"train_numbers": len(trains),
            "THOP1_COD": dict(codes), "CIRC_TYP": dict(types), "zeros": dict(zeros),
            **({"OP1_COD": dict(op_codes)} if op_codes else {}),
            "name_matches": name_matches, "located": located, "unmatched": sorted(unmatched)}}),
        "csv": info, "complete_records": complete, "accepted": complete - rejected,
        "rejected": rejected, "reject_examples": examples, "missing": dict(missing),
        "observed_dates": dict(sorted(dates.items())), "anomalies": dict(anomalies),
        "missing_dates": None if partial else gaps,
        "ptcar": {"distinct": len(ids), "matched_ids": len(ids - unmatched),
                  "matched_rows": matched, "unmatched_ids": len(unmatched)},
        "blocking": bool(rejected or (not partial and gaps)),
    }


def verify_archive(document: dict, root: Path) -> Path:
    """Derive the only valid archive path from checked metadata."""
    plan, evidence = document.get("plan"), document.get("acquisition")
    if (document.get("manifest_version") != 1 or document.get("status") != "acquired"
            or not isinstance(plan, dict) or not isinstance(evidence, dict)
            or planned_manifest(plan)["plan_sha256"] != document.get("plan_sha256")):
        raise ValueError("Invalid acquisition manifest or plan fingerprint")
    source = plan["source_id"]
    contract = load_config()["sources"]["historical" if source == "catalogue" else source]
    period = plan["requested_period"]
    validate_period(contract["period"], period["value"])
    fmt = "json" if source == "catalogue" else contract["format"]
    scope = evidence["scope"]
    if (period["kind"] != contract["period"] or plan["dataset"] != contract["dataset"]
            or plan["expected_format"] != fmt or scope != plan["scope"]
            or scope not in ("full", "partial")):
        raise ValueError("Incompatible source, format or scope")
    size = evidence["size_bytes"]
    if (type(size) is not int or type(evidence["transferred_bytes"]) is not int
            or type(plan["download"]["max_bytes"]) is not int
            or not 0 < size <= evidence["transferred_bytes"] <= plan["download"]["max_bytes"]):
        raise ValueError("Inconsistent transfer size")
    if evidence.get("content_length") is not None and str(size) != evidence["content_length"]:
        raise ValueError("Inconsistent Content-Length")
    if scope == "partial":
        span = re.fullmatch(r"bytes 0-(\d+)/(\d+)", evidence["content_range"] or "")
        if (source != "historical" or evidence["http_status"] != 206 or not span
                or int(span[1])+1 != size or int(span[2]) <= size
                or plan["download"]["prefix_bytes"] != size):
            raise ValueError("Invalid partial acquisition")
    elif evidence["http_status"] != 200 or evidence["content_range"] or plan["download"]["prefix_bytes"]:
        raise ValueError("A range cannot be a full acquisition")
    checksum = evidence["sha256"]
    if not re.fullmatch(r"[a-f0-9]{64}", checksum):
        raise ValueError("Invalid SHA-256")
    relative = f"archive/{source}/{period['value']}/{scope}/{checksum}.{fmt}"
    path = root.resolve() / relative
    if path.resolve() != path or evidence["archive_path"] != relative:
        raise ValueError("Invalid archive path")
    if path.stat().st_size != size or digest(path) != checksum:
        raise ValueError("Archive size or SHA-256 mismatch")
    return path


def check_prefix(archive: Path, root: Path, month: str, plan: dict) -> None:
    """Pin new transfers to reviewed evidence. Preserve the initial legacy plan."""
    # verify_archive already recomputed the digest and enforced the archive filename.
    policy = approved(month, "verify", archive_sha=archive.stem)
    version = plan.get("expected_version")
    if version is None and policy.get("legacy_plan") == planned_manifest(plan)["plan_sha256"]:
        version = policy["versions"][0]
    if version not in policy["versions"] or plan["download"]["max_bytes"] > policy["max_mib"] * 1048576:
        raise ValueError("Unapproved transfer policy or file version")
    sha = version["prefix"]
    prefix = root.resolve() / "archive/historical" / month / "partial" / (sha + ".csv")
    if (archive.stat().st_size != version["size"] or prefix.resolve() != prefix
            or prefix.stat().st_size != 1048576 or digest(prefix) != sha):
        raise ValueError("File size or reviewed prefix changed")
    with archive.open("rb") as stream:
        if stream.read(1048576) != prefix.read_bytes():
            raise ValueError("First MiB differs from approved prefix")


def validate_manifest(path: Path, root: Path = STORE) -> dict:
    """Return a structured report even on invalid input. Never promote a batch."""
    report = {"report_version": 1, "manifest": path.name, "status": "blocked",
              "complete_batch": False}
    try:
        report["manifest_sha256"] = digest(path)
        document = read_json(path)
        archive = verify_archive(document, root)
        evidence, plan = document["acquisition"], document["plan"]
        source = plan["source_id"]
        period = plan["requested_period"]["value"]
        partial = evidence["scope"] == "partial"
        report.update(run_id=evidence["run_id"], source=source, requested_period=period,
                      scope=evidence["scope"], sha256=evidence["sha256"])
        if source == "historical":
            files = m1_files()
            ids = {row["ptcarid"]: row for row in m1_points(files)}
            if not partial:
                check_prefix(archive, root, period, plan)
                report["prefix_verified"] = True
                if "expected_version" in plan:
                    report["verified_version"] = plan["expected_version"]
            report.update(historical_profile(archive, period, partial, ids))
            report["reference_snapshot"] = "2026-12-26"
            if report["blocking"]:
                report["error"] = "Rejected records or incomplete monthly coverage"
                return report
        elif source == "catalogue":
            report["resolved_url"] = resolve_file(read_json(archive), period)
        else:
            total, rows = envelope(read_json(archive))
            if len(rows) != total:
                raise ValueError("Partial API page cannot establish complete coverage")
            report.update(json_profile(source, rows, period))
            if source == "national" and period == "2025-01":
                previous = m1_files()["data/raw/monthly_punctuality/sample_20261226.json"]
                report["matches_m1"] = rows == read_json(previous)["results"]
                report["same_bytes_m1"] = digest(previous) == evidence["sha256"]
        report["status"] = "partial" if partial else "checked"
        report["complete_batch"] = not partial and source != "catalogue"
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        report["error"] = str(error)
    return report
