"""Sequential 2025 release. Each transfer has a durable, single-use reservation."""
import argparse
import json
from http.client import HTTPSConnection
from time import monotonic
from urllib.parse import urlsplit

from ingestion.acquire import acquire
from ingestion.config import load_config
from ingestion.manifest import build_plan
from ingestion.sources import records_url, MIB
from ingestion.validate import STORE, validate_manifest

MONTHS = tuple(f"2025-{m:02}" for m in range(3, 13))
STATE = STORE / "annual_2025"


def plan(source, month):
    return build_plan(load_config(), source, "month", month)["plan"]


def record(path, value):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, indent=2), encoding="utf8")
    temp.replace(path)


def fetch(month, kind, request, url, cap, prefix=None, *, state=STATE):
    """Never replay a failed transfer automatically outside its bounded HTTP attempts."""
    marker = state / f"{month}-{kind}.json"
    if not marker.exists():
        with marker.open("x") as stream:
            json.dump({"reserved": cap}, stream)
        doc = acquire(request, url, STORE, max_bytes=cap, prefix_bytes=prefix)
        record(marker, doc["acquisition"])
    evidence = json.loads(marker.read_text())
    if "run_id" not in evidence:
        raise ValueError(f"Unresolved transfer reservation: {marker.name}")
    path = STORE / "manifests" / (evidence["run_id"] + ".json")
    doc = json.loads(path.read_text())
    if (doc["acquisition"] != evidence or evidence["final_url"] != urlsplit(url)._replace(query="").geturl()
            or doc["plan"].get("filters") != request.get("filters")
            or evidence["transferred_bytes"] > cap or doc["plan"]["source_id"] != request["source_id"]
            or doc["plan"]["requested_period"]["value"] != month):
        raise ValueError("Transfer evidence mismatch")
    report_file = STORE / "reports" / path.name
    start = monotonic()
    report = validate_manifest(path)
    if report["status"] != ("partial" if prefix else "checked"):
        record(state / (path.stem + "-blocked.json"), report)
        raise ValueError(str(report.get("error", "blocked")))
    if report_file.exists():
        if report != json.loads(report_file.read_text()):
            raise ValueError("Existing report changed")
    else:
        record(report_file, report)
        record(state / (path.stem + "-validation.json"), monotonic()-start)
    return report


def preflight(months=MONTHS, *, state=STATE):
    for month in months:
        config = plan("historical", month)
        filters = {"where": f"mois=date'{month}-01'", "limit": 1}
        lookup = {**config, "source_id": "catalogue", "expected_format": "json",
                  "filters": filters, "mode": "filtered_api"}
        catalog = fetch(month, "catalogue", lookup, records_url(config, filters), 5*MIB, state=state)
        url = catalog["resolved_url"]
        if not url.endswith("/Data_raw_punctuality_" + month.replace("-", "") + ".csv"):
            raise ValueError(url)
        target = urlsplit(url)
        connection = HTTPSConnection(target.hostname, timeout=30)
        try:
            connection.request("HEAD", target.path)
            reply = connection.getresponse()
            size = int(reply.getheader("Content-Length", "0"))
            print(month, reply.status, size, flush=True)
            if reply.status != 200 or not MIB < size <= 599*MIB:
                raise ValueError("HEAD or transfer limit")
            record(state / (month+"-head.json"), dict(size=size, url=url, run=catalog["run_id"]))
        finally:
            connection.close()


def stage(month):
    """Reuse the single preflight catalogue, validate a prefix and load inactive versions."""
    from ingestion.months import CONFIG, approved
    from ingestion.database import connect
    from ingestion.load import load
    from ingestion.inputs import verified_input
    from ingestion.reconcile_month import main as reconcile
    import tomllib

    start = monotonic()
    done = STATE / (month+"-staged.json")
    if done.exists():
        return
    head = json.loads((STATE / (month+"-head.json")).read_text())
    path = STORE / "manifests" / (head["run"] + ".json")
    cat = validate_manifest(path)
    if (cat["status"] != "checked" or cat["requested_period"] != month
            or cat["resolved_url"] != head["url"] or not MIB < head["size"] <= 599*MIB):
        raise ValueError("Invalid catalogue evidence")
    hist = dict(plan("historical", month), catalogue_run_id=head["run"])
    prefix = fetch(month, "prefix", hist, head["url"], MIB, MIB)
    evidence = json.loads((STATE / (month+"-prefix.json")).read_text())
    if evidence["content_range"] != f"bytes 0-{MIB-1}/{head['size']}":
        raise ValueError("Prefix and HEAD differ")
    version = dict(size=head["size"], prefix=prefix["sha256"])
    national = plan("national", month)
    filters = {"where": f"maand=date'{month}-01'", "limit": 1}
    nat = fetch(month, "national", dict(national, filters=filters),
                records_url(national, filters), 5*MIB)
    if nat["complete_records"] != 1 or nat["observed_periods"] != [month] or nat["anomalies"]:
        raise ValueError(f"National mismatch {nat}")
    print(month, "prefix and national checked", flush=True)
    original = CONFIG.read_bytes()
    if month in tomllib.loads(original.decode())["months"]:
        raise ValueError("Unexpected existing gate")
    section = (f'\n[months."{month}"]\nfull = true\nload = true\nmax_mib = 599\n'
               f'versions = [{{size = {version["size"]}, prefix = "{version["prefix"]}"}}]\n')
    def gate(text):
        tmp = CONFIG.with_suffix(".annual.tmp")
        tmp.write_bytes(original + text.encode())
        tmp.replace(CONFIG)
    gate(section)
    closed = ""
    try:
        if approved(month, "full")["versions"] != [version]:
            raise ValueError("Policy mismatch")
        full = fetch(month, "full", dict(hist, expected_version=version), head["url"], 599*MIB)
        print(month, full["accepted"], "validated", flush=True)
        ids = {}
        timings = {}
        for report in (full, nat):
            source = report["source"]
            ts = monotonic()
            batch = verified_input(STORE / "manifests" / (report["run_id"]+".json"))
            timings[source+"_recheck"] = monotonic()-ts
            ts = monotonic()
            with connect(target="main") as db:
                result = load(db, batch, target="main")
            timings[source+"_load"] = monotonic()-ts
            ids[source] = result["batch_id"]
        ts = monotonic()
        reconcile(month, ids)
        timings["reconcile"] = monotonic()-ts
        timings["stage"] = monotonic()-start
        closed = section.replace("= true", "= false") + f'archived_sha256 = ["{full["sha256"]}"]\n'
        record(done, dict(ids=ids, timings=timings))
        print(month, "staged", timings, flush=True)
    finally:
        gate(closed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", action="store_true")
    args = parser.parse_args()
    STATE.mkdir(exist_ok=True)
    if args.stage:
        for period in MONTHS:
            stage(period)
    else:
        preflight()
