"""Publish verified files without replacing existing content."""

import hashlib
import json
import os
import re
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


def directory(root: Path, *parts: str) -> Path:
    """Keep generated paths inside a trusted local root, including on Windows."""
    root = root.resolve()
    current = root
    for part in parts:
        if not re.fullmatch(r"[a-z0-9_-]+", part) or (
            os.name == "nt" and os.path.isreserved(part)
        ):
            raise ValueError("Invalid archive path component")
        current = current / part
        if current.resolve() != current:
            raise ValueError("Linked archive directories are not allowed")
    current.mkdir(parents=True, exist_ok=True)
    return current


@contextmanager
def temporary(folder: Path) -> Iterator[Path]:
    """Create on the destination filesystem and discard on every normal exit."""
    with tempfile.NamedTemporaryFile(dir=folder, suffix=".part", delete=False) as file:
        path = Path(file.name)
    try:
        yield path
    finally:
        path.unlink(missing_ok=True)


def publish(part: Path, digest: str, extension: str) -> Path:
    """An atomic hard link makes a complete file visible only if the name is free."""
    if not re.fullmatch(r"[a-f0-9]{64}", digest) or extension not in ("csv", "json"):
        raise ValueError("Invalid archive filename")
    target = part.with_name(f"{digest}.{extension}")
    try:
        os.link(part, target)
    except FileExistsError:
        if target.is_symlink() or not target.is_file() or target.resolve() != target:
            raise ValueError("Unsafe archive destination")
        with target.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError("Existing archive failed verification")
    return target


def save_manifest(root: Path, document: dict) -> None:
    """A run is discoverable only after its complete manifest is published."""
    folder = directory(root, "manifests")
    run_id = document["acquisition"]["run_id"]
    if not re.fullmatch(r"[0-9a-f]{32}", run_id):
        raise ValueError("Invalid run ID")
    with temporary(folder) as part:
        part.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
        os.link(part, folder / f"{run_id}.json")
