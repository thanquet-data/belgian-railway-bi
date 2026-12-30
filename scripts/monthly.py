"""One reviewed month at a time. Default operation is strictly offline/read-only on PostgreSQL."""
import argparse
import hashlib
import json
import logging
import subprocess
import sys

from ingestion.database import ROOT, connect
from ingestion.inputs import verified_input
from ingestion.load import load
from ingestion.manifest import validate_period
from ingestion.months import approved
from ingestion.reconcile_month import main as reconcile
from ingestion.sources import MIB, records_url
from ingestion.validate import STORE
from scripts.annual_2025 import fetch, plan, preflight, record
from scripts.publish_2025 import ACTIVE, evidence, read

STATE = STORE / "monthly"
SOURCES = ("historical", "national")


def inspect_prefix(month):
    """Reserve only the catalogue and first MiB. Never enable the full gate."""
    if month.startswith("2025-"):
        raise ValueError("2025 is sealed")
    logging.info("Catalogue and HEAD")
    preflight([month], state=STATE)
    head = read(STATE / f"{month}-head.json")
    hist = dict(plan("historical", month), catalogue_run_id=head["run"])
    logging.info("Check prefix against the reviewed version")
    prefix = fetch(month, "prefix", hist, head["url"], MIB, MIB, state=STATE)
    version = dict(size=head["size"], prefix=prefix["sha256"])
    if read(STATE / f"{month}-prefix.json")["content_range"] != f"bytes 0-{MIB-1}/{head['size']}":
        raise ValueError("Inconsistent range")
    return head, hist, version


def stage(month):
    """Reuse durable transfer reservations. No SQL pointer updates."""
    done = STATE / f"{month}-staged.json"
    if done.exists():
        return read(done)["ids"]
    policy = approved(month, "full")
    approved(month, "load")
    head, hist, version = inspect_prefix(month)
    if version not in policy["versions"]:
        raise ValueError("Unreviewed version")
    filters = {"where": f"maand=date'{month}-01'", "limit": 1}
    national = plan("national", month)
    logging.info("Archive and validate national")
    nat = fetch(month, "national", dict(national, filters=filters),
                records_url(national, filters), 5*MIB, state=STATE)
    if nat["complete_records"] != 1 or nat["observed_periods"] != [month] or nat["anomalies"]:
        raise ValueError("National mismatch")
    logging.info("Archive and validate full CSV")
    full = fetch(month, "full", dict(hist, expected_version=version), head["url"],
                 min(599, policy["max_mib"])*MIB, state=STATE)
    if full["blocking"] or full["rejected"] or full["missing_dates"] or not full["prefix_verified"]:
        raise ValueError("Incomplete month")
    ids = {}
    for report in (full, nat):
        batch = verified_input(STORE / "manifests" / (report["run_id"]+".json"))
        logging.info("Load inactive %s", batch.source)
        with connect(target="main") as db:
            ids[batch.source] = load(db, batch, target="main")["batch_id"]
    record(done, dict(ids=ids))
    return ids


def token(rows):
    """Approval binds both UUIDs, period, hashes, row counts and absent predecessors."""
    return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def selection(db, month):
    return {s: uid for s, period, uid, _ in db.execute(ACTIVE) if period == month and s in SOURCES}


def publish(month, rows, approval):
    if not approval or approval != token(rows):
        raise ValueError("Approval does not match the reviewed pair")
    expected = {r[0]: r[2] for r in rows}
    with connect(admin=True, target="main") as db, db.transaction():
        if db.execute("select current_database()").fetchone()[0] != "railway_bi":
            raise ValueError("Unexpected target")
        current = selection(db, month)
        if current == expected:
            return
        if current:
            raise ValueError("Replacement requires separate review")
        db.execute("""create temporary table release_request(
            source text primary key, period text, id uuid, previous_id uuid,
            fingerprint text, manifest_hash text, n bigint) on commit drop""")
        for row in rows:
            db.execute("insert into pg_temp.release_request values (%s,%s,%s,%s,%s,%s,%s)", row)
        db.execute((ROOT/"sql/raw/004_publish_month.sql").read_text("utf8"))
        if selection(db, month) != expected:
            raise ValueError("Activation mismatch")


def final(month):
    """Compare active raw versions to the target month, including national counts."""
    with connect(admin=True, target="main") as db, db.transaction():
        db.execute("set transaction isolation level repeatable read, read only")
        ids = selection(db, month)
        key = int(month.replace("-", ""))
        actual = db.execute("""select count(*), count(distinct service_date),
            count(*) filter(where arrival_eligible),count(*) filter(where arrival_under_six_minutes),
            count(*) filter(where arrival_major),count(*) filter(where departure_eligible),
            count(*) filter(where departure_under_six_minutes),count(*) filter(where departure_major),
            count(*) filter(where arrival_eligible and delay_arr>0),
            sum(delay_arr) filter(where arrival_eligible and delay_arr>0),
            count(*) filter(where real_date_arr<>service_date or real_date_dep<>service_date),
            count(*) filter(where train_no='' or ptcar_no='')
            from analytics_marts.fct_observations where month_key=%s
            having bool_and(batch_id=%s)""", (key, ids["historical"])).fetchone()
        raw = db.execute((ROOT/"sql/analysis/annual_candidates.sql").read_text(),
                         ([ids["historical"]],)).fetchone()
        national = db.execute("""select count(*) from analytics_marts.fct_national_monthly n
            join raw.national_monthly r using(batch_id)
            where month_key=%s and batch_id=%s and reg=(payload->>'reg')::int
            and tel=(payload->>'tel')::int and reg_neutr=(payload->>'reg_neutr')::int""",
            (key, ids["national"])).fetchone()
        if not raw or raw[0] != month or raw[1:] != actual or national != (1,):
            raise ValueError("Mart mismatch")
        logging.info("Reconciled %s observations", actual[0])


def run(month, mode, approval):
    validate_period("month", month)
    if mode == "check":
        reconcile(month)
        final(month)
        return
    if month.startswith("2025-"):
        raise ValueError("2025 is sealed")
    if mode == "inspect":
        print(json.dumps(inspect_prefix(month)[2]))
        return
    if mode == "stage":
        ids = stage(month)
        reconcile(month, ids)
        logging.info("Review IDs %s. Close both gates and pin archived_sha256=%s",
                     ids, read(STATE / f"{month}-full.json")["sha256"])
        return
    rows = evidence(month, STATE)
    reconcile(month, {r[0]: r[2] for r in rows})
    signature = token(rows)
    if mode == "review":
        print(json.dumps(rows, indent=2), "Approval:", signature)
        return
    logging.info("Verify approval and publish atomically")
    publish(month, rows, approval)
    marker = STATE / f"{month}-built.json"
    if not marker.exists() or read(marker) != signature:
        logging.info("Building dbt. Do not refresh Desktop yet.")
        subprocess.run([sys.executable, "scripts/run_dbt.py", "build"], cwd=ROOT, check=True)
    reconcile(month)
    final(month)
    subprocess.run([sys.executable, "-m", "scripts.bi_reader"], cwd=ROOT, check=True)
    record(marker, signature)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--month", required=True)
    parser.add_argument("--mode", choices=["check","inspect","stage","review","publish"], default="check")
    parser.add_argument("--approve")
    args = parser.parse_args()
    if (args.mode == "publish") != bool(args.approve):
        parser.error("--approve is required exclusively for publish")
    STATE.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s",
                        handlers=[logging.StreamHandler(), logging.FileHandler(STATE/"pipeline.log")])
    try:
        logging.info("Start %s %s", args.month, args.mode)
        with connect(target="main") as lock:
            if not lock.execute("select pg_try_advisory_lock(370025)").fetchone()[0]:
                raise ValueError("Another monthly run is active")
            run(args.month, args.mode, args.approve)
        logging.info("Completed %s", args.mode)
        return 0
    except Exception as exc:
        logging.error("Stopped: %s. Check evidence before resuming.",
                      str(exc) if isinstance(exc, ValueError) else type(exc).__name__)
        return 1


if __name__ == "__main__":
    sys.exit(main())
