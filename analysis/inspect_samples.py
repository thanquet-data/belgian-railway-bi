"""Inspect local Infrabel JSON samples without changing them."""

import json
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
SOURCES = ("daily_punctuality", "monthly_punctuality", "operational_points")


def inspect_sample(path):
    response = json.loads(path.read_bytes())
    rows = response["results"]
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError(f"{path}: expected a list of records in results")

    # Inspect every row. A field may have a value in one row and null in another.
    fields = {}
    for row in rows:
        for name, value in row.items():
            if name not in fields:
                fields[name] = set()
            fields[name].add(type(value).__name__)

    print(f"\n{path.parent.name}/{path.name}")
    for key, value in response.items():
        print(f"  {key}: {type(value).__name__}")
    # The API count covers all matches, even when only one page was saved.
    print(f"  Saved: {len(rows)} | API matches: {response['total_count']}")
    print(f"  Fields: {len(fields)}")
    for name, types in fields.items():
        print(f"    {name}: {', '.join(sorted(types))}")


if __name__ == "__main__":
    for source in SOURCES:
        paths = sorted((RAW / source).glob("sample_*.json"))
        if not paths:
            raise FileNotFoundError(f"No local samples in {RAW / source}")
        for path in paths:
            inspect_sample(path)
