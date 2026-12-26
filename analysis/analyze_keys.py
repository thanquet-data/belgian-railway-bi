"""M1-F: read archived responses and print diagnostic tables."""
import json
from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data/raw"
STOP = "ptcar_lg_nm_nl"


def sample(source):
    path = RAW / source / "sample_20261226.json"
    return pd.DataFrame(json.loads(path.read_bytes())["results"]).convert_dtypes()


def reference():
    folder = RAW / "operational_points/full_20261226"
    rows = []
    for path in sorted(folder.glob("*.json")):
        page = json.loads(path.read_bytes())
        assert int(path.stem) == len(rows)
        assert page["total_count"] == 1359
        assert len(page["results"]) == min(100, 1359 - len(rows))
        rows.extend(page["results"])
    assert len(rows) == 1359
    points = pd.DataFrame(rows).convert_dtypes()
    ids = points["ptcarid"]
    exact = pd.Series([json.dumps(r, sort_keys=True) for r in rows])
    print("Reference rows, missing IDs, repeated IDs, exact repeats:",
          len(rows), ids.isna().sum(), ids.duplicated().sum(), exact.duplicated().sum())
    assert ids.notna().all() and ids.is_unique
    return points


def keys(df):
    trip = ["datdep", "train_serv", "train_no"]
    stop = trip + [STOP]
    tests = [["train_no"], ["datdep", "train_no"], trip,
             trip + ["relation_direction"], stop,
             stop + ["planned_time_arr"], stop + ["planned_time_dep"]]
    print("Fields | incomplete | distinct | repeated groups | rows in repeats | excess | max")
    for fields in tests:
        # Only complete keys can establish uniqueness.
        complete = df.dropna(subset=fields)
        sizes = complete.groupby(fields).size()
        repeated = sizes[sizes > 1]
        print("+".join(fields), len(df) - len(complete), len(sizes),
              len(repeated), repeated.sum(), len(complete) - len(sizes), sizes.max(), sep=" | ")
    print("Missing per component:", df[stop + ["relation_direction", "planned_time_arr",
          "planned_time_dep"]].isna().sum().to_dict())


def names(df, points):
    # Compare literal French and Dutch names. Multiple aliases of one ID count once.
    fields = [c for c in points if c.endswith(("dutch", "french"))]
    aliases = points.melt(id_vars="ptcarid", value_vars=fields, value_name=STOP)
    pairs = aliases.dropna().drop_duplicates([STOP, "ptcarid"])
    sizes = pairs.groupby(STOP).size()
    print("Reference names with multiple IDs:", (sizes > 1).sum())
    candidates = pairs.groupby(STOP)["ptcarid"].agg(list)
    print("Ambiguous names:", candidates[sizes > 1].to_dict())
    print("Initial sample IDs covered:", sample("operational_points").ptcarid.isin(points.ptcarid).sum())
    # Attach a list, never expand one observation into multiple rows.
    result = df.merge(candidates.rename("IDs"), on=STOP, how="left", validate="many_to_one")
    assert len(result) == len(df)
    counts = result["IDs"].str.len().fillna(0)
    print("Rows by candidate count:", counts.value_counts().to_dict())
    print(result[[STOP, "IDs"]].drop_duplicates(STOP).to_string(index=False))
    print("Exact long Dutch name coverage:",
          df[STOP].isin(points.longnamedutch).sum(), "rows")
    print("Matching fields:", aliases[aliases[STOP].isin(df[STOP])].variable.unique())


def gaps(df):
    def arrival(kind):
        return pd.to_datetime(df[kind + "_date_arr"] + " " + df[kind + "_time_arr"],
                              format="%Y-%m-%d %H:%M:%S")

    seconds = (arrival("real") - arrival("planned")).dt.total_seconds()
    valid = df.assign(gap=df.delay_arr - seconds).dropna(subset=["gap"]).copy()
    print("Reported minus calculated:", valid.gap.value_counts().to_dict())
    valid["flag"] = valid.gap.eq(50)
    valid["scheduled_second"] = valid.planned_time_arr.str[-2:]
    valid["minute_second"] = valid.planned_time_arr.str[3:]
    print(valid.groupby(["minute_second", STOP]).flag.agg(["sum", "size"]).query("sum > 0", engine="python"))
    for field in [STOP, "train_no", "relation_direction", "scheduled_second"]:
        print(valid.groupby(field).flag.agg(["sum", "size"]))
    print(valid.loc[valid.flag, [STOP, "train_no", "planned_time_arr", "real_time_arr",
                                 "delay_arr"]].to_string(index=False))


def monthly():
    row = sample("monthly_punctuality").iloc[0]
    assert row.maand == "2025-01" and row.tel > 0
    calculated = 100 * row.reg / row.tel
    print("January: numerator, denominator, calculated %, published %, difference (pp)",
          row.reg, row.tel, calculated, row.regelmaat, calculated - row.regelmaat)
    print("Same at two decimals:", f"{calculated:.2f}" == f"{row.regelmaat:.2f}")


if __name__ == "__main__":
    daily = sample("daily_punctuality")
    keys(daily)
    names(daily, reference())
    gaps(daily)
    monthly()
