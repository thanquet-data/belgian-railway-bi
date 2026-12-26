"""Read-only acceptance checks for the first January load after M3 publication."""
import json
import time

from psycopg import sql
from psycopg.rows import dict_row

from .database import ROOT, connect
from .readers import HISTORICAL, read_json
from .validate import STORE, digest


def compare(db):
    report = read_json(STORE / "reports/7fae6aa4bd7c4c0b8eaeb6408326c3b6.json")
    monthly, points = report["monthly"], report["ptcar"]
    expected = dict(observations=report["accepted"], train_numbers=monthly["train_numbers"],
                    point_ids=points["distinct"], matched_ids=points["matched_ids"],
                    matched_rows=points["matched_rows"], name_matches=monthly["name_matches"],
                    located=monthly["located"], zero_arr=monthly["zeros"]["ARR"],
                    zero_dep=monthly["zeros"]["DEP"], **report["anomalies"])
    with db.cursor(row_factory=dict_row) as cur:
        cur.execute((ROOT / "sql/raw/reconcile_2025_01.sql").read_text("utf8"))
        actual = cur.fetchone()
    print(json.dumps(actual))
    if any(actual[k] != v for k,v in expected.items()):
        raise ValueError("SQL and validation metrics differ")

    dates = dict(db.execute("""SELECT to_char(to_date(datdep,'DDMONYYYY'),'YYYY-MM-DD'), count(*)
        FROM raw.historical_calls GROUP BY 1""").fetchall())
    if dates != report["observed_dates"]:
        raise ValueError("Daily distribution differs")
    for field in ("thop1_cod","circ_typ"):
        values = db.execute(sql.SQL("SELECT {},count(*) FROM raw.historical_calls GROUP BY 1")
                            .format(sql.Identifier(field))).fetchall()
        if dict(values) != monthly[field.upper()]:
            raise ValueError("Code distribution differs")
    counts = sql.SQL(",").join(sql.SQL("count(*) FILTER (WHERE {}='')").format(
        sql.Identifier(k.lower())) for k in HISTORICAL)
    blanks = db.execute(sql.SQL("SELECT {} FROM raw.historical_calls").format(counts)).fetchone()
    if any(n != report["missing"].get(k,0) for k,n in zip(HISTORICAL,blanks,strict=True)):
        raise ValueError("Empty fields differ")
    selected = db.execute("""SELECT source,period,batch_id::text,fingerprint FROM raw.current_batch
        JOIN raw.batch USING(source,period,batch_id,scope) ORDER BY source""").fetchall()
    if selected != [
        ("historical","2025-01","fe92e716-01c7-4921-93b0-2ffbd3952f7d",
         "00ac8d75ba9e24d3738748a4af5a92c5df7126d46d444c4a79844f6e1e7bd192"),
        ("national","2025-01","be7be41e-5904-4705-af08-1f9f85a701e7",
         "39758bcb36259b56ae6824d237bd35721853d75c20a1c0c054d915e633d57229"),
        ("points","2026-12-26","1612053e-27f8-4aba-8331-be7d8001dd8c",
         "912416925c3e69b8983ca8f83654dc0588035543a09f066ffc16472480e125c9")]:
        raise ValueError("January active versions changed")
    totals = db.execute("""SELECT (SELECT count(*) FROM raw.historical_calls),
        (SELECT count(*) FROM raw.operational_points),
        (SELECT count(DISTINCT payload->>'ptcarid') FROM raw.operational_points),
        (SELECT count(*) FROM raw.national_monthly),
        (SELECT count(*) FROM raw.batch), (SELECT count(*) FROM raw.current_batch),
        (SELECT count(*) FROM raw.active_historical_calls),
        (SELECT count(*) FROM raw.active_national_monthly),
        (SELECT count(*) FROM raw.active_operational_points)""").fetchone()
    if totals != (expected["observations"],1359,1359,1,3,3,1965004,1,1359):
        raise ValueError("Unexpected volumes or publication")
    files = db.execute("""SELECT archive_path,sha256,row_count FROM raw.batch_file""").fetchall()
    if len(files)!=16 or sum(r[2] for r in files)!=sum((totals[0],1359,1)):
        raise ValueError("File counts differ")
    for name,sha,_ in files:
        path = (ROOT/name).resolve()
        if not path.is_relative_to(ROOT/"data") or digest(path)!=sha:
            raise ValueError("File provenance mismatch")
    for table in ("national_monthly","operational_points"):
        query = sql.SQL("""SELECT count(*) FROM raw.{} t JOIN raw.batch_file f USING(batch_id,part)
            WHERE f.sha256=%s AND t.payload=(%s::jsonb->'results'->(row_no-1)::int)""")
        matched = sum(db.execute(query.format(sql.Identifier(table)),(sha,(ROOT/name).read_text("utf8")))
                      .fetchone()[0] for name,sha,_ in files if name.endswith(".json"))
        if matched != (1 if table=="national_monthly" else 1359):
            raise ValueError("JSON content mismatch")
    print("Daily counts, codes, blanks, volumes, file hashes and JSON payloads agree")
    print(db.execute("""SELECT relname,pg_total_relation_size(oid),pg_indexes_size(oid)
        FROM pg_class WHERE relnamespace='raw'::regnamespace AND relkind='r' ORDER BY 1""").fetchall())


if __name__ == "__main__":
    start = time.monotonic()
    with connect(target="main") as db, db.transaction():
        db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        compare(db)
    print("SQL reconciliation seconds", round(time.monotonic()-start,3))
