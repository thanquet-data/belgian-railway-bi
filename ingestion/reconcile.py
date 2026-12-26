"""Read-only independent SQL comparison with the recorded M3-D pilot findings."""
from psycopg.rows import dict_row

from .database import ROOT, connect

EXPECTED = dict(calls=6091, ids=288, trains=265, day_one=6091, empty_code=543,
                empty_arr=263, empty_dep=260, zero_arr=64, zero_dep=121,
                negative_arr=2119, negative_dep=1269, mismatch_arr=1589, mismatch_dep=519,
                plus50_arr=280, plus50_dep=0, matched=6091, active_calls=0,
                points=1359, unique_points=1359, national=1, national_match=1,
                files=16, versions=3)


def main():
    with connect() as db, db.transaction(), db.cursor(row_factory=dict_row) as cur:
        cur.execute("SET TRANSACTION READ ONLY")
        cur.execute((ROOT / "sql/raw/reconcile.sql").read_text("utf8"))
        result = cur.fetchone()
        print(result)
        if any(result[key] != value for key, value in EXPECTED.items()):
            raise SystemExit("Pilot reconciliation failed")
        print(f"{len(EXPECTED)} checks passed")


if __name__ == "__main__":
    main()
