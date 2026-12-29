"""Read-only monthly reconciliation, including inactive candidates by explicit ID."""
import argparse
import hashlib
import json
from psycopg import sql
from psycopg.rows import dict_row
from .database import ROOT, connect
from .manifest import validate_period
from .readers import historical_columns
from .validate import digest

JANUARY = [
        ("historical","2025-01","fe92e716-01c7-4921-93b0-2ffbd3952f7d",
         "00ac8d75ba9e24d3738748a4af5a92c5df7126d46d444c4a79844f6e1e7bd192"),
        ("national","2025-01","be7be41e-5904-4705-af08-1f9f85a701e7",
         "39758bcb36259b56ae6824d237bd35721853d75c20a1c0c054d915e633d57229"),
        ("points","2026-12-26","1612053e-27f8-4aba-8331-be7d8001dd8c",
         "912416925c3e69b8983ca8f83654dc0588035543a09f066ffc16472480e125c9")]


def metrics(db, report, call_id, point_id):
    monthly, points = report["monthly"], report["ptcar"]
    expected = dict(observations=report["accepted"], train_numbers=monthly["train_numbers"],
                    point_ids=points["distinct"], matched_ids=points["matched_ids"],
                    matched_rows=points["matched_rows"], name_matches=monthly["name_matches"],
                    located=monthly["located"], zero_arr=monthly["zeros"].get("ARR",0),
                    zero_dep=monthly["zeros"].get("DEP",0), **report["anomalies"])
    with db.cursor(row_factory=dict_row) as cur:
        cur.execute((ROOT / "sql/raw/reconcile_2025_01.sql").read_text("utf8"), (point_id, call_id))
        actual = cur.fetchone()
    print(json.dumps(actual))
    for key in ("negative_delay_arr","negative_delay_dep","delay_arr_mismatch","delay_dep_mismatch",
                "delay_arr_plus_50s","delay_dep_plus_50s"):
        expected.setdefault(key, 0)
    if any(actual[k] != v for k,v in expected.items()):
        raise ValueError("SQL and validation metrics differ")

    dates = dict(db.execute("""SELECT to_char(to_date(datdep,'DDMONYYYY'),'YYYY-MM-DD'), count(*)
        FROM raw.historical_calls WHERE batch_id=%s GROUP BY 1""", (call_id,)).fetchall())
    if dates != report["observed_dates"]:
        raise ValueError("Daily distribution differs")
    columns = historical_columns(report["requested_period"])
    for field in ("thop1_cod","circ_typ","op1_cod"):
        if field.upper() not in columns:
            continue
        values = db.execute(sql.SQL("SELECT {},count(*) FROM raw.historical_calls WHERE batch_id=%s GROUP BY 1")
                            .format(sql.Identifier(field)), (call_id,)).fetchall()
        if dict(values) != monthly[field.upper()]:
            raise ValueError("Code distribution differs")
    counts = sql.SQL(",").join(sql.SQL("count(*) FILTER (WHERE {}='')").format(
        sql.Identifier(k.lower())) for k in columns)
    blanks = db.execute(sql.SQL("SELECT {} FROM raw.historical_calls WHERE batch_id=%s").format(counts), (call_id,)).fetchone()
    if any(n != report["missing"].get(k,0) for k,n in zip(columns,blanks,strict=True)):
        raise ValueError("Empty fields differ")


def compare(db, month, candidates=None):
    validate_period("month", month)
    rows = db.execute("""SELECT source,period,batch_id::text,fingerprint FROM raw.current_batch
        JOIN raw.batch USING(source,period,batch_id,scope)
        WHERE period=%s OR source='points' ORDER BY source""", (month,)).fetchall()
    if [r for r in rows if r[0]=="points"] != JANUARY[2:]:
        raise ValueError("Reference snapshot changed")
    if not candidates and month=="2025-01" and rows != JANUARY:
        raise ValueError("January active versions changed")
    ids = {r[0]:r[2] for r in rows}
    if candidates:
        ids.update(candidates)
    if set(ids) != {"historical","national","points"}:
        raise ValueError("Missing monthly version")
    for source, uid in ids.items():
        period = month if source!="points" else JANUARY[2][1]
        batch = db.execute("""SELECT b.row_count,r.validation,b.fingerprint,r.manifest_sha256,r.manifest_path
            FROM raw.batch b JOIN raw.ingestion_run r USING(batch_id)
            WHERE b.batch_id=%s AND b.period=%s AND b.source=%s AND b.scope='full'
            AND r.status='loaded' AND r.validation->>'status'='checked'""",
            (uid,period,source)).fetchone()
        if not batch:
            raise ValueError("No matching loaded full batch")
        n, report, fingerprint, manifest_hash, manifest = batch
        path = (ROOT / manifest).resolve()
        if not path.is_relative_to(ROOT) or digest(path) != manifest_hash:
            raise ValueError("Manifest fingerprint mismatch")
        files = db.execute("""SELECT part,archive_path,sha256,row_count FROM raw.batch_file
            WHERE batch_id=%s ORDER BY part""",(uid,)).fetchall()
        ordered = "".join(f"{part}:{sha}\n" for part,_,sha,_ in files)
        if (len(files)!=(14 if source=="points" else 1) or sum(f[3] for f in files)!=n
                or hashlib.sha256(ordered.encode()).hexdigest()!=fingerprint):
            raise ValueError("File counts or fingerprint differ")
        for part,name,sha,count in files:
            path=(ROOT/name).resolve()
            if not path.is_relative_to(ROOT/"data") or digest(path)!=sha:
                raise ValueError("Archive integrity mismatch")
            if source!="historical":
                table = "national_monthly" if source=="national" else "operational_points"
                query=sql.SQL("""SELECT count(*), count(*) FILTER (
                    WHERE payload=(%s::jsonb->'results'->(row_no-1)::int))
                    FROM raw.{} WHERE batch_id=%s AND part=%s""").format(sql.Identifier(table))
                if db.execute(query,(path.read_text("utf8"),uid,part)).fetchone()!=(count,count):
                    raise ValueError("JSON content mismatch")
        if source=="historical":
            metrics(db,report,uid,ids["points"])
        if source=="national" and (n!=1 or report["observed_periods"] != [month]):
            raise ValueError("National month mismatch")
        print(source,period,uid,n,fingerprint,manifest_hash)


def main(month, candidates=None):
    with connect(target="main") as db, db.transaction():
        db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        compare(db,month,candidates)


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--month",required=True)
    parser.add_argument("--candidates",nargs=2,metavar=("HISTORICAL_UUID","NATIONAL_UUID"))
    args=parser.parse_args()
    main(args.month,dict(zip(("historical","national"),args.candidates)) if args.candidates else None)
