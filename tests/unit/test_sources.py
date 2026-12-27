"""M3-D synthetic contract tests. No network, credentials or M1 files."""

import csv
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ingestion.config import load_config
from ingestion.manifest import acquired_manifest, build_plan
from ingestion.readers import DAILY, HISTORICAL, NATIONAL, csv_records, read_json
from ingestion.sources import MIB, historical_prefix, point_snapshot, resolve_file
from ingestion.validate import historical_profile, json_profile, validate_manifest

URL = "https://fr.ftp.opendatasoft.com/infrabel/PunctualityHistory/Data_raw_punctuality_202501.csv"
ENTRY = {"mois": "2025-01", "link_to_data": URL}


def page(*rows, total=3):
    return {"results": list(rows), "total_count": total}


def point(key):
    return {"ptcarid": key}


class AdapterTests(unittest.TestCase):
    def test_catalogue(self):
        self.assertEqual(resolve_file(page(ENTRY, total=1), "2025-01"), URL)

    def test_catalogue_schema_drift(self):
        with self.assertRaisesRegex(ValueError, "extra"):
            resolve_file(page(dict(ENTRY, extra=True), total=1), "2025-01")

    def test_ambiguous_wrong_or_unsafe_catalogue(self):
        for invalid in [page(total=0), page(ENTRY, total=2),
                        page(dict(ENTRY, mois="2024-01"), total=1),
                        page(dict(ENTRY, link_to_data="https://invalid.example/a.csv"), total=1)]:
            with self.assertRaises(ValueError):
                resolve_file(invalid, "2025-01")

    def test_independent_caps(self):
        plan = build_plan(load_config(), "historical", "month", "2025-01")["plan"]
        with tempfile.TemporaryDirectory() as work, patch("ingestion.acquire.acquire") as fetch:
            path = Path(work) / "catalogue.json"
            path.write_text(json.dumps(page(ENTRY, total=1)))
            fetch.side_effect = [{"acquisition": {"archive_path": path.name, "run_id": "test"}}, {}]
            historical_prefix(plan, path.parent)
            catalogue, prefix = fetch.call_args_list
            self.assertEqual(catalogue.kwargs, {"max_bytes": 5 * MIB})
            self.assertEqual(prefix.args[1], URL)
            self.assertEqual(prefix.kwargs, {"max_bytes": MIB, "prefix_bytes": MIB})

    def test_only_approved_full_month(self):
        # Use a month outside the real rollout so a missing prefix cannot mask a policy error.
        plan = build_plan(load_config(), "historical", "month", "2099-12")["plan"]
        with patch("ingestion.acquire.acquire") as fetch, self.assertRaises(ValueError):
            historical_prefix(plan, Path("."), full=True)
        fetch.assert_not_called()

    def test_full_budget(self):
        plan = build_plan(load_config(), "historical", "month", "2025-01")["plan"]
        with tempfile.TemporaryDirectory() as work, patch("ingestion.acquire.acquire") as fetch:
            path = Path(work) / "catalogue.json"
            path.write_text(json.dumps(page(ENTRY, total=1)))
            fetch.side_effect = [{"acquisition": {"archive_path": path.name, "run_id": "test"}}, {}]
            historical_prefix(plan, path.parent, full=True)
            self.assertEqual(fetch.call_args_list[0].kwargs, {"max_bytes": 5 * MIB})
            self.assertEqual(fetch.call_args_list[1].kwargs, {"max_bytes": 700 * MIB})

    def test_stable_pagination(self):
        pages = [page(point("02"), point("9")), page(point("10"))]
        def provider(query):
            self.assertEqual(query["order_by"], "ptcarid asc")
            return pages[query["offset"] // 2]
        self.assertEqual(point_snapshot(provider, 2), [point("02"), point("9"), point("10")])

    def test_pagination_drift_duplicates_and_order(self):
        for last in [page(point("2")), page(point("1")), page(point("4"), total=4),
                     page(), page(point(None))]:
            pages = iter([page(point("2"), point("3")), last])
            with self.assertRaises(ValueError):
                point_snapshot(lambda _: next(pages), 2)


class ReaderTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.path = self.root / "synthetic.csv"

    def data(self, separator=";", **changes):
        stream = io.StringIO(newline="")
        writer = csv.DictWriter(stream, fieldnames=HISTORICAL, delimiter=separator)
        writer.writeheader()
        row = dict(DATDEP="02JAN2025", TRAIN_NO="004", PTCAR_NO="007",
                   RELATION='Line; "A",\nB', DELAY_ARR="-5", DELAY_DEP="0")
        writer.writerow({**row, **changes})
        return stream.getvalue().encode()

    def profile(self, data, partial=True):
        self.path.write_bytes(data)
        return historical_profile(self.path, "2025-01", partial, {"007"})

    def test_csv_formats_and_identifiers(self):
        for sep in (",", ";", "\t", "|"):
            self.path.write_bytes(b"\xef\xbb\xbf" + self.data(sep))
            info = {}
            rows = list(csv_records(self.path, False, info))
            self.assertEqual(len(rows), 1)
            self.assertTrue(info["bom"])
            self.assertEqual(info["delimiter"], sep)
            self.assertEqual(rows[0][1], "004")
            self.assertEqual(rows[0][2], 'Line; "A",\nB')

    def test_prefix_cut_in_character_or_quote(self):
        for tail in [b"02JAN2025;\xc3", b'02JAN2025;"unfinished\nmore', b'"open\n']:
            result = self.profile(self.data() + tail)
            self.assertTrue(result["csv"]["incomplete_tail"])
            self.assertEqual(result["complete_records"], 1)
            self.assertEqual(result["rejected"], 0)

    def test_full_csv_does_not_ignore_bad_tail(self):
        with self.assertRaises(ValueError):
            self.profile(self.data() + b'"open\n', partial=False)

    def test_missing_extra_or_duplicate_header(self):
        for replacement in [b"", b"OTHER;PTCAR_NO;", b"TRAIN_NO;"]:
            with self.assertRaises(ValueError):
                self.profile(self.data().replace(b"PTCAR_NO;", replacement))

    def test_rejected_record_and_missing_values(self):
        result = self.profile(self.data() + b"bad;width\n")
        self.assertEqual((result["accepted"], result["rejected"]), (1, 1))
        self.assertTrue(result["blocking"])
        self.assertEqual(result["missing"]["REAL_DATE_ARR"], 1)
        self.assertNotIn("DELAY_DEP", result["missing"])
        self.assertEqual(result["anomalies"]["negative_delay_arr"], 1)
        self.assertEqual(result["ptcar"]["matched_ids"], 1)

    def test_wrong_service_period(self):
        self.assertTrue(self.profile(self.data(DATDEP="01FEB2025"))["blocking"])

    def test_january_dialect_and_midnight(self):
        data = self.data(",", DATDEP="01JAN2025", THOP1_COD="=", CIRC_TYP="1",
                         REAL_DATE_ARR="02JAN2025", PLANNED_DATE_ARR="01JAN2025",
                         REAL_TIME_ARR="0:00:05", PLANNED_TIME_ARR="23:59:55", DELAY_ARR="10")
        report = self.profile(data)
        self.assertEqual(report["observed_dates"], {"2025-01-01": 1})
        self.assertEqual(report["anomalies"], {})
        self.assertFalse(report["blocking"])

    def test_invalid_calendar_and_clock(self):
        for fields in [dict(DATDEP="32JAN2025"), dict(DATDEP="01XYZ2025"),
                       dict(REAL_TIME_DEP="24:00:01"), dict(REAL_TIME_DEP="6:07")]:
            self.assertEqual(self.profile(self.data(**fields))["rejected"], 1)

    def test_unmatched_text_id(self):
        report = self.profile(self.data(PTCAR_NO="7"))
        self.assertEqual(report["ptcar"]["unmatched_ids"], 1)
        self.assertEqual(report["ptcar"]["matched_rows"], 0)

    def test_partial_and_full_coverage(self):
        self.assertIsNone(self.profile(self.data())["missing_dates"])
        result = self.profile(self.data(), partial=False)
        self.assertTrue(result["blocking"])
        self.assertEqual(len(result["missing_dates"]), 30)

    def test_synthetic_complete_month(self):
        body = self.data()
        for day in range(2, 32):
            if day != 2:
                body += self.data(DATDEP=f"{day:02d}JAN2025").split(b"\n", 1)[1]
        body += self.data(DATDEP="01JAN2025").split(b"\n", 1)[1]
        result = self.profile(body, partial=False)
        self.assertFalse(result["blocking"])
        self.assertEqual(result["complete_records"], 31)

    def test_daily_has_its_own_contract(self):
        row = dict.fromkeys(DAILY)
        row.update(datdep="2026-12-25", delay_arr=0)
        result = json_profile("daily", [row], "2026-12-25")
        self.assertNotIn("delay_arr", result["missing"])
        self.assertEqual(result["missing"]["delay_dep"], 1)
        with self.assertRaises(ValueError):
            json_profile("daily", [row], "2026-12-24")
        with self.assertRaises(ValueError):
            json_profile("daily", [dict(row, ptcar_no="001")], "2026-12-25")

    def test_mismatch_without_rejection(self):
        data = self.data(REAL_DATE_ARR="02JAN2025", PLANNED_DATE_ARR="02JAN2025",
                         REAL_TIME_ARR="11:38:05", PLANNED_TIME_ARR="11:38:00", DELAY_ARR="55")
        result = self.profile(data)
        self.assertEqual(result["anomalies"]["delay_arr_plus_50s"], 1)
        self.assertFalse(result["blocking"])

    def test_invalid_json(self):
        for data in [b"{", b'{"a":1,"a":2}', b'{"a":NaN}', b"[]"]:
            self.path.write_bytes(data)
            with self.assertRaises(ValueError):
                read_json(self.path)

    def test_national_contract(self):
        row = dict.fromkeys(NATIONAL, 1)
        row.update(jaar="2025", maand="2025-01")
        self.assertEqual(json_profile("national", [row], "2025-01")["complete_records"], 1)
        for bad in [dict(row, maand="2025-02"), dict(row, extra=5), dict(row, tel="1"),
                    {k: v for k, v in row.items() if k != "tel"}]:
            with self.assertRaises(ValueError):
                json_profile("national", [bad], "2025-01")

    def manifest(self):
        plan = build_plan(load_config(), "historical", "month", "2025-01")["plan"]
        data = self.data()
        size = len(data)
        plan["scope"] = "partial"
        plan["download"].update(max_bytes=size, prefix_bytes=size)
        sha = hashlib.sha256(data).hexdigest()
        relative = f"archive/historical/2025-01/partial/{sha}.csv"
        path = self.root / relative
        path.parent.mkdir(parents=True)
        path.write_bytes(data)
        doc = acquired_manifest(plan, dict(run_id="synthetic", size_bytes=size,
            transferred_bytes=size, scope="partial", sha256=sha, archive_path=relative,
            http_status=206, content_range=f"bytes 0-{size-1}/{size+100}"))
        self.path.write_text(json.dumps(doc))
        return path

    def test_hash_mismatch(self):
        path = self.manifest()
        path.write_bytes(b"x" * path.stat().st_size)
        self.assertEqual(validate_manifest(self.path, self.root)["status"], "blocked")

    def test_modified_plan(self):
        self.manifest()
        doc = read_json(self.path)
        doc["plan"]["requested_period"]["value"] = "2025-02"
        self.path.write_text(json.dumps(doc))
        self.assertIn("fingerprint", validate_manifest(self.path, self.root)["error"])

    def test_invalid_manifest(self):
        self.path.write_bytes(b'{"broken":')
        report = validate_manifest(self.path, self.root)
        self.assertEqual(report["status"], "blocked")
        self.assertFalse(report["complete_batch"])

    def test_partial_manifest(self):
        self.manifest()
        with patch("ingestion.validate.m1_files", return_value={}), \
                patch("ingestion.validate.m1_points", return_value=[point("007")]):
            report = validate_manifest(self.path, self.root)
        self.assertEqual(report["status"], "partial")
        self.assertFalse(report["complete_batch"])
        doc = read_json(self.path)
        doc["acquisition"]["scope"] = "full"
        self.path.write_text(json.dumps(doc))
        self.assertEqual(validate_manifest(self.path, self.root)["status"], "blocked")
