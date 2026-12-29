"""Synthetic monthly calendars, version guards and DST wall clocks."""
import calendar
import csv
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ingestion.months import approved
from ingestion.readers import HISTORICAL, historical_columns
from ingestion.sources import historical_prefix
from ingestion.validate import check_prefix, historical_profile


class MonthlyTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.file = self.root / "sample.csv"

    def profile(self, month, skip=0, **extra):
        year, number = map(int, month.split("-"))
        name = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()[number-1]
        with self.file.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=historical_columns(month))
            writer.writeheader()
            for day in range(1, calendar.monthrange(year, number)[1]+1):
                if day != skip:
                    writer.writerow(dict(DATDEP=f"{day:02d}{name}{year}", PTCAR_NO="001", **extra))
        return historical_profile(self.file, month, False, {"001"})

    def test_new_column_is_required_and_independent(self):
        report = self.profile("2025-09", OP1_COD="P", THOP1_COD="D")
        self.assertEqual(report["monthly"]["OP1_COD"], {"P": 30})
        self.assertEqual(report["monthly"]["THOP1_COD"], {"D": 30})
        self.file.write_text(",".join(HISTORICAL) + "\n")
        with self.assertRaisesRegex(ValueError, "OP1_COD"):
            historical_profile(self.file, "2025-09", True, {})

    def test_new_column_not_accepted_in_old_month(self):
        self.file.write_text(",".join(historical_columns("2025-12")) + "\n")
        with self.assertRaisesRegex(ValueError, "OP1_COD"):
            historical_profile(self.file, "2025-08", True, {})

    def test_calendar_lengths(self):
        for month, n in [("2025-02",28),("2024-02",29),("2025-04",30),("2025-01",31)]:
            with self.subTest(month=month):
                result = self.profile(month)
                self.assertEqual(result["accepted"], n)
                self.assertFalse(result["blocking"])

    def test_missing_leap_day(self):
        result = self.profile("2024-02", skip=29)
        self.assertTrue(result["blocking"])
        self.assertEqual(result["missing_dates"], ["2024-02-29"])

    def test_next_month_timestamp(self):
        result = self.profile("2025-02", PLANNED_DATE_ARR="28FEB2025", REAL_DATE_ARR="01MAR2025",
                              PLANNED_TIME_ARR="23:59:50", REAL_TIME_ARR="0:00:10", DELAY_ARR="20")
        self.assertFalse(result["blocking"])
        self.assertEqual(result["anomalies"], {})

    def test_clock_change_preserves_unexplained_hour(self):
        for month, day in [("2025-03","30MAR2025"), ("2025-10","26OCT2025")]:
            result = self.profile(month, PLANNED_DATE_ARR=day, REAL_DATE_ARR=day,
                                  PLANNED_TIME_ARR="01:59:59", REAL_TIME_ARR="03:00:00", DELAY_ARR="1")
            self.assertFalse(result["blocking"])
            self.assertEqual(result["anomalies"]["delay_arr_mismatch"], 31)

    def test_unapproved_month(self):
        for action in ("full","load"):
            with self.assertRaises(ValueError):
                approved("2099-12",action)

    def test_closed_transfer_preserves_only_pinned_offline_replay(self):
        config = self.root / "months.toml"
        sha = "a"*64
        config.write_text(f'''[months."2099-12"]
full = false
load = false
max_mib = 2
archived_sha256 = ["{sha}"]
versions = [{{size=1500000,prefix="{sha}"}}]
''')
        with patch("ingestion.months.CONFIG",config):
            approved("2099-12","verify",archive_sha=sha)
            with self.assertRaises(ValueError):
                approved("2099-12","verify",archive_sha="b"*64)
            for action in ("full","load"):
                with self.assertRaises(ValueError):
                    approved("2099-12",action,archive_sha=sha)

    def test_reviewed_prefix_and_wrong_revision(self):
        data = b"x"*1048576
        sha = hashlib.sha256(data).hexdigest()
        folder = self.root/"archive/historical/2024-02/partial"
        folder.mkdir(parents=True)
        (folder/(sha+".csv")).write_bytes(data)
        version = {"prefix":sha,"size":len(data)+1}
        self.file.write_bytes(data+b"1")
        plan = {"download":{"max_bytes":2097152},"expected_version":version}
        with patch("ingestion.validate.approved",return_value={"versions":[version],"max_mib":2}):
            check_prefix(self.file,self.root,"2024-02",plan)
            self.file.write_bytes(b"y"+data)
            with self.assertRaises(ValueError):
                check_prefix(self.file,self.root,"2024-02",plan)

    def test_synthetic_authorized_transfer_and_filename(self):
        body = b"x"*1048576
        sha = hashlib.sha256(body).hexdigest()
        policy = {"versions":[{"size":2000000,"prefix":sha}], "max_mib":4}
        plan = {"dataset":"fixture","requested_period":{"value":"2024-02"}}
        url = "https://fr.ftp.opendatasoft.com/infrabel/PunctualityHistory/Data_raw_punctuality_202402.csv"
        catalog = {"acquisition":{"archive_path":"catalog.json","run_id":"fixture"}}
        with patch("ingestion.sources.approved",return_value=policy), patch("ingestion.acquire.acquire") as fetch:
            with self.assertRaises(ValueError):
                historical_prefix(plan,self.root,full=True)
            fetch.assert_not_called()
            folder = self.root/"archive/historical/2024-02/partial"
            folder.mkdir(parents=True)
            (folder/(sha+".csv")).write_bytes(body)
            fetch.return_value = catalog
            for link in (url.replace("202402","202401"),url):
                entry = {"mois":"2024-02","link_to_data":link}
                (self.root/"catalog.json").write_text(json.dumps({"total_count":1,"results":[entry]}))
                if link != url:
                    with self.assertRaises(ValueError):
                        historical_prefix(plan,self.root,full=True)
                    self.assertEqual(fetch.call_count,1)
                else:
                    historical_prefix(plan,self.root,full=True)
                    self.assertEqual(fetch.call_args.kwargs["max_bytes"],4*1048576)
                    self.assertEqual(fetch.call_args.args[0]["expected_version"],policy["versions"][0])
