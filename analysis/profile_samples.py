"""Print Markdown profiles for local samples. No downloads or file writes."""

import json
from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def canonical(value):
    # Compare nested objects independently of the order of JSON keys.
    return json.dumps(value, sort_keys=True, ensure_ascii=False)


def temporal(series, fmt):
    """Keep the original strings intact and count unsuccessful parses."""
    parsed = pd.to_datetime(series, format=fmt, errors="coerce")
    invalid = (series.notna() & parsed.isna()).sum()
    valid = parsed.dropna()
    span = "no valid values"
    if not valid.empty:
        span = f"{valid.min():{fmt}} to {valid.max():{fmt}}"
    print(f"- {series.name}: {span} ({invalid} invalid)")
    return parsed


def daily(df):
    temporal(df["datdep"], "%Y-%m-%d")
    for event in ("arr", "dep"):
        timestamps = {}
        for kind in ("planned", "real"):
            date = df[f"{kind}_date_{event}"]
            time = df[f"{kind}_time_{event}"]
            temporal(date, "%Y-%m-%d")
            temporal(time, "%H:%M:%S")
            # Include the event date so a midnight crossing is possible.
            timestamps[kind] = pd.to_datetime(
                date + " " + time, format="%Y-%m-%d %H:%M:%S", errors="coerce"
            )

        delay = df[f"delay_{event}"]
        seconds = (timestamps["real"] - timestamps["planned"]).dt.total_seconds()
        comparable = seconds.notna() & delay.notna()
        different = comparable & seconds.ne(delay)
        print(f"- {event}: {comparable.sum()} comparable, {different.sum()} mismatches")
        for gap, count in (delay - seconds)[different].value_counts().items():
            print(f"- Reported minus calculated: {gap:+g} seconds on {count} rows")
        print(f"- {delay.name} (seconds): {delay.lt(0).sum()} negative, "
              f"{delay.eq(0).sum()} zero, {delay.gt(0).sum()} positive")
        stats = delay.describe().round(2)
        print(f"- {delay.name} statistics: " + ", ".join(
            f"{key} = {value}" for key, value in stats.items()
        ))


def profile(path):
    rows = json.loads(path.read_bytes())["results"]
    df = pd.DataFrame(rows).convert_dtypes()
    duplicates = pd.Series([canonical(row) for row in rows]).duplicated().sum()
    print(f"\n## {path.parent.name} / {path.name}\n")
    print(f"{len(df)} rows, {len(df.columns)} columns, {duplicates} repeated rows.\n")
    print("| Field | pandas dtype | Absent | Null | Missing % | Zero | Distinct |")
    print("| --- | --- | ---: | ---: | ---: | ---: | ---: |")
    for name, col in df.items():
        # A missing key and an explicit JSON null both become missing in pandas.
        absent = sum(name not in row for row in rows)
        nulls = sum(name in row and row[name] is None for row in rows)
        missing_pct = 100 * col.isna().mean()
        zeros = col.eq(0).sum() if pd.api.types.is_numeric_dtype(col) else "-"
        distinct = col.dropna().map(canonical).nunique()
        print(f"| {name} | {col.dtype} | {absent} | {nulls} | {missing_pct:.2f} "
              f"| {zeros} | {distinct} |")

    print()
    if path.parent.name == "daily_punctuality":
        daily(df)
    elif path.parent.name == "monthly_punctuality":
        temporal(df["jaar"], "%Y")
        temporal(df["maand"], "%Y-%m")
        if len(df) == 1:
            for name, col in df.select_dtypes(include="number").items():
                print(f"- {name}: {col.iloc[0]}")
    else:
        for axis in ("lat", "lon"):
            values = df["geo_point_2d"].str.get(axis)
            print(f"- {axis}: {values.count()} values, {values.min()} to {values.max()}")


if __name__ == "__main__":
    for source in ("daily_punctuality", "monthly_punctuality", "operational_points"):
        paths = sorted((RAW / source).glob("sample_*.json"))
        if not paths:
            raise FileNotFoundError(f"No samples in {RAW / source}")
        for path in paths:
            profile(path)
