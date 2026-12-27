"""Bind COPY inputs to verified M3 evidence or the fixed M1 page inventory."""
import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

from .readers import read_json
from .validate import ROOT, STORE, digest, m1_files, validate_m1, validate_manifest


@dataclass(frozen=True)
class Part:
    path: Path
    sha: str
    count: int


@dataclass(frozen=True)
class Batch:
    source: str
    period: str
    scope: str
    manifest: str
    report: dict
    parts: tuple[Part, ...]

    @property
    def fingerprint(self) -> str:
        ordered = "".join(f"{i}:{p.sha}\n" for i, p in enumerate(self.parts, 1))
        return hashlib.sha256(ordered.encode()).hexdigest()

    @property
    def count(self) -> int:
        return sum(p.count for p in self.parts)


def m1_snapshot() -> Batch:
    """Rebuild validation from Markdown without synthesizing acquisition metadata."""
    report = validate_m1()
    report["manifest_sha256"] = digest(ROOT / report["manifest"])
    files = m1_files()
    parts = []
    for offset in range(0, 1359, 100):
        path = files[f"data/raw/operational_points/full_20261226/{offset:04}.json"]
        parts.append(Part(path, digest(path), min(100, 1359 - offset)))
    if report["points_snapshot"]["complete_records"] != 1359:
        raise ValueError("Unexpected M1 snapshot count")
    return Batch("points", "2026-12-26", "full", report["manifest"], report, tuple(parts))


def checked_report(path: Path, store: Path) -> dict:
    """Require the saved report to agree with a new offline validation."""
    path = path.resolve()
    if path.parent != (store / "manifests").resolve():
        raise ValueError("Expected a local ingestion manifest")
    report = validate_manifest(path, store)
    if report["status"] not in ("checked", "partial"):
        raise ValueError("Blocked archive. Run validate for diagnostics")
    if report != read_json(store / "reports" / path.name):
        raise ValueError("Saved report differs from current validation")
    if path.stem != report["run_id"]:
        raise ValueError("Unexpected manifest filename")
    return report


def verified_input(path: Path, store: Path = STORE) -> Batch:
    """Bind the CSV to its independently archived catalogue entry."""
    report = checked_report(path, store)
    source = report["source"]
    if source not in ("historical", "national"):
        raise ValueError("Unsupported pilot source or run ID")
    if source == "historical" and report["scope"] == "full":
        if not report.get("prefix_verified") or not report["complete_batch"]:
            raise ValueError("Missing monthly prefix evidence or incomplete batch")
    document = read_json(path)
    if digest(path) != report["manifest_sha256"]:
        raise ValueError("Manifest changed")
    if source == "historical":
        link = document["plan"].get("catalogue_run_id", "")
        if not isinstance(link, str) or not re.fullmatch("[a-f0-9]{32}", link):
            raise ValueError("Missing or invalid catalogue run ID")
        catalogue = checked_report(store / "manifests" / f"{link}.json", store)
        if (catalogue["source"] != "catalogue"
                or catalogue["requested_period"] != report["requested_period"]
                or catalogue["resolved_url"] != document["acquisition"]["final_url"]):
            raise ValueError("Catalogue does not match the CSV")
    archive = store / document["acquisition"]["archive_path"]
    part = Part(archive, report["sha256"], report["complete_records"])
    return Batch(source, report["requested_period"], report["scope"],
                 "data/ingestion/manifests/" + path.name, report, (part,))


def check_publication(batch: Batch, publish: bool) -> None:
    if publish and batch.source == "historical":
        raise ValueError("Historical publication is locked")
    if publish and batch.scope != "full":
        raise ValueError("Partial batches cannot be published")
