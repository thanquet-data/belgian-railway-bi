"""Read public source metadata without loading database settings."""

import re
import tomllib
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[1] / "config" / "sources.toml"

# Each reader requires its own combination of period, mode and payload.
PROFILES = {
    "historical": ("month", "catalogue_file", "csv", "monthly"),
    "national": ("month", "filtered_api", "json", "monthly"),
    "points": ("snapshot", "paged_api", "json", "quarterly"),
    "daily": ("date", "paged_api", "json", "daily"),
}


def positive_int(value: object, field: str) -> None:
    """Reject booleans as well as missing, negative and fractional limits."""
    if type(value) is not int or value <= 0:
        raise ValueError(f"{field} must be a positive integer")


def load_config(path: Path = CONFIG) -> dict:
    """Validate the entire TOML file before exposing any plan."""
    with path.open("rb") as stream:
        config = tomllib.load(stream)
    if set(config) != {"sources", "download"}:
        raise ValueError("Expected only [download] and [sources] sections")
    settings = config["download"]
    keys = {"timeout_seconds", "deadline_seconds", "attempts", "chunk_bytes"}
    if not isinstance(settings, dict) or set(settings) != keys:
        raise ValueError("Invalid [download] settings")
    for key in keys:
        positive_int(settings[key], key)
    if settings["timeout_seconds"] > settings["deadline_seconds"]:
        raise ValueError("Timeout exceeds the batch deadline")

    sources = config["sources"]
    if not isinstance(sources, dict) or set(sources) != set(PROFILES):
        raise ValueError("Expected historical, national, points and daily sources")
    for name, profile in PROFILES.items():
        validate_source(name, sources[name], profile)
    return config


def validate_source(name: str, source: dict, profile: tuple[str, ...]) -> None:
    """Reject unexpected settings, incompatible periods and non-public URLs."""
    fields = ("period", "mode", "format", "frequency")
    required = {"dataset", "description", "url", "license", "contract", *fields}
    if not isinstance(source, dict) or set(source) - required - {"max_mib", "page_size"}:
        raise ValueError(f"{name}: unexpected source configuration")
    for key in required:
        if not isinstance(source.get(key), str) or not source[key].strip():
            raise ValueError(f"{name}: missing or invalid {key}")
    if tuple(source[k] for k in fields) != profile:
        raise ValueError(f"{name}: incompatible period, mode, format or frequency")
    dataset = source["dataset"]
    if not re.fullmatch(r"[a-z0-9-]+", dataset) or source["url"] != (
        f"https://opendata.infrabel.be/explore/dataset/{dataset}/"
    ):
        raise ValueError(f"{name}: expected the public Infrabel dataset URL")
    if source["license"] != "CC0-1.0":
        raise ValueError(f"{name}: review the source license")
    if source["contract"] not in ("confirmed", "provisional"):
        raise ValueError(f"{name}: unknown contract status")
    if name == "historical" and source["contract"] != "provisional":
        raise ValueError("Historical CSV contract still requires real-file review")
    if "max_mib" in source:
        positive_int(source["max_mib"], f"{name}.max_mib")
    if source["mode"] == "paged_api":
        positive_int(source.get("page_size"), f"{name}.page_size")
    elif "page_size" in source:
        raise ValueError(f"{name}: page_size requires a paged API")
