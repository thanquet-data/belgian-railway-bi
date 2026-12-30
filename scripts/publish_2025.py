"""One owner transaction over all validated 2025 pairs. Never activates a subset."""
import argparse
import calendar
import hashlib
import json
from time import monotonic

from ingestion.database import ROOT, connect
from ingestion.months import approved
from ingestion.reconcile_month import JANUARY
from ingestion.validate import STORE, digest, verify_archive
from scripts.annual_2025 import MONTHS, STATE, record

BASE = sorted(JANUARY + [
    ("historical", "2025-02", "108836c8-fef8-4abb-9e40-407b9069da21",
     "b267067e7ae6e617e809aa85e2714c5975d2d21663857052b6d70497d34c86d6"),
    ("national", "2025-02", "86119f3d-0bee-4e29-bbd7-bcd8c3d80880",
     "048343c3462225cac41e6c9477c2320ad57e7a339bb5d91be2f72005e9f6a326")
])
ACTIVE = """select source,period,batch_id::text,fingerprint from raw.current_batch
            join raw.batch using(source,period,batch_id,scope) order by 1,2"""


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def evidence(month, state=STATE):
    stage = read(state / f"{month}-staged.json")
    result = []
    for source, kind in (("historical", "full"), ("national", "national")):
        acquired = read(state / f"{month}-{kind}.json")
        manifest = STORE / "manifests" / (acquired["run_id"] + ".json")
        doc = read(manifest)
        report = read(STORE / "reports" / manifest.name)
        verify_archive(doc, STORE)
        sha = acquired["sha256"]
        if (doc["acquisition"] != acquired or report["manifest_sha256"] != digest(manifest)
                or report["sha256"] != sha or report["requested_period"] != month
                or report["source"] != source or report["status"] != "checked"
                or report["scope"] != "full" or not report["complete_batch"]):
            raise ValueError(f"{month} incomplete evidence")
        if source == "historical":
            policy = approved(month, "verify", archive_sha=sha)
            if (policy["full"] or policy["load"] or report["blocking"] or report["rejected"]
                    or not report["prefix_verified"] or report["missing_dates"]
                    or len(report["observed_dates"]) != calendar.monthrange(int(month[:4]),int(month[-2:]))[1]):
                raise ValueError("Historical checks not complete")
        elif report["anomalies"] or report["complete_records"] != 1:
            raise ValueError("National checks not complete")
        fp = hashlib.sha256(f"1:{sha}\n".encode()).hexdigest()
        result.append((source,month,stage["ids"][source],None,fp,digest(manifest),report["complete_records"]))
    return result


def publish():
    requests = [row for month in MONTHS for row in evidence(month)]
    expected = sorted(BASE + [(s,m,i,fp) for s,m,i,_,fp,_,_ in requests])
    baseline = read(STATE / "baseline.json")
    if baseline["ids"] != {i: [s,m] for s,m,i,_ in expected if s != "points"}:
        raise ValueError("Run annual candidate checks on the exact requested batches")
    counts = {row[0]:row[1] for row in baseline["calls"]}
    if (sum(row[2] for row in baseline["calls"]) != 365
            or any(counts.get(m) != n for s,m,_,_,_,_,n in requests if s == "historical")):
        raise ValueError("Incomplete coverage or inconsistent candidate counts")
    if len(set(r[2] for r in expected)) != 25:
        raise ValueError("Incomplete annual request")
    start = monotonic()
    with connect(admin=True,target="main") as db, db.transaction():
        q = db.execute
        if q("select current_database(), current_user").fetchone() != ("railway_bi","railway_admin"):
            raise ValueError("Unexpected target")
        q("lock table raw.batch,raw.batch_file,raw.ingestion_run,raw.historical_calls,raw.national_monthly,raw.operational_points in share mode nowait")
        q("lock table raw.current_batch in access exclusive mode nowait")
        if q(ACTIVE).fetchall() != BASE:
            raise ValueError("Existing pointers changed")
        q("""create temporary table release_request(
            source text primary key, period text not null, id uuid not null, previous_id uuid,
            fingerprint text not null, manifest_hash text not null, n bigint not null check(n>0)
        ) on commit drop""")
        publish_sql = (ROOT / "sql/raw/004_publish_month.sql").read_text("utf8")
        for month in MONTHS:
            q("delete from pg_temp.release_request")
            for row in requests:
                if row[1] == month:
                    q("insert into pg_temp.release_request values (%s,%s,%s,%s,%s,%s,%s)",row)
            q(publish_sql)
        if q(ACTIVE).fetchall() != expected or q("""
            select count(*) from raw.current_batch c join raw.batch b using(batch_id)
            join raw.approved_version a using(batch_id) where c.scope='full'
            and a.fingerprint=b.fingerprint and a.approved_rows=b.row_count""").fetchone() != (25,):
            raise ValueError("Annual selection or registry drift")
    record(STATE/"publication.json",dict(seconds=monotonic()-start,active=expected))
    print("Committed 25 verified active versions", monotonic()-start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--publish-2025", action="store_true", required=True)
    parser.parse_args()
    publish()
