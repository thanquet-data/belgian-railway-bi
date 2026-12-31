"""Build the static 2025 report from the local BI reader snapshot."""
import json
import time
from collections import defaultdict

from scripts.bi_reader import ROOT, SECRET, psycopg

DATA = ROOT / "web/assets/data"


def reader():
    return psycopg.connect(host="127.0.0.1", dbname="railway_bi", user="railway_bi_reader",
                           password=SECRET.read_text("ascii").strip().split("=", 1)[1],
                           options="-c default_transaction_read_only=on -c search_path=analytics_marts")


def pool(rows):
    return [sum(x for x in col if x is not None) if any(x is not None for x in col)
            else None for col in zip(*rows)]


def build(db):
    queries = (ROOT / "sql/analysis/web_exports.sql").read_text().split(";")

    def get(i):
        print("Query", i+1, flush=True)
        return db.execute(queries[i]).fetchall()

    official = get(0)
    points = {k: v for k, *v in get(1)}
    relations = {k: v for k, *v in get(2)}
    pairs = sorted(set(tuple(v) for v in relations.values()), key=str)
    ids = {k: pairs.index(tuple(v)) for k, v in relations.items()}
    daily, slices = [], defaultdict(list)
    for date, key, *values in get(3):
        if sum(values[9:]) != values[0]:
            raise ValueError("Unexpected band")
        if key is None:
            daily.append([date, *values[:9]])
        else:
            slices[date, ids[key]].append(values)
    network = defaultdict(list)
    observed = defaultdict(set)
    for month, key, point, *values in get(4):
        observed[month].add(point)
        observed[0].add(point)
        network[month, ids[key], point].append(values)
    cells = defaultdict(list)
    for month, key, day, hour, *values in get(5):
        if hour is None:
            raise ValueError("Missing hour")
        cells[month, ids[key], day, hour].append(values)
    if (len(official), len(daily), len(observed[0]), sum(r[1] for r in daily)) != (
            12, 365, 676, 22427357):
        raise ValueError("Unexpected release")
    used = sorted(observed[0], key=lambda k: points[k][0])
    index = {k: i for i, k in enumerate(used)}
    return {
        "overview": dict(days=sorted(daily), national=official,
                         counts=[len(observed[m]) for m in range(13)]),
        "network": dict(points=[points[k] for k in used], pairs=pairs,
                        rows=sorted([m, i, index[k], *pool(v)] for (m, i, k), v in network.items())),
        "operations": dict(pairs=pairs,
                           days=sorted([*k, *pool(v)] for k, v in slices.items()),
                           slots=sorted([*k, *pool(v)] for k, v in cells.items()))
    }


if __name__ == "__main__":
    start = time.monotonic()
    with reader() as conn:
        conn.execute("set transaction isolation level repeatable read")
        result = build(conn)
    DATA.mkdir(parents=True, exist_ok=True)
    for name, payload in result.items():
        path = DATA / (name + ".json")
        path.write_bytes(json.dumps(payload, separators=(",", ":"), allow_nan=False).encode())
        print(name, path.stat().st_size)
    print("Seconds", time.monotonic()-start)
