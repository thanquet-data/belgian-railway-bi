"""M3-B checks. No external services, database or credentials are required."""

import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from ingestion.__main__ import main
from ingestion.config import CONFIG, load_config

CASES = (
    ("historical", "--month", "2025-01"),
    ("national", "--month", "2025-01"),
    ("points", "--snapshot", "2026-12-26"),
    ("daily", "--date", "2026-12-25"),
)


def cli(*args: str) -> tuple[int, str, str]:
    """Capture argparse exits and both streams without a shell."""
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        try:
            code = main(list(args))
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


class PlanningTests(unittest.TestCase):
    def test_public_config(self):
        sources = load_config()["sources"]
        self.assertEqual(set(sources), {case[0] for case in CASES})
        self.assertEqual(sources["historical"]["contract"], "provisional")
        self.assertEqual(sources["points"]["page_size"], 100)

    def test_invalid_config(self):
        text = CONFIG.read_text(encoding="utf-8")
        changes = [
            ("attempts = 3", "attempts = true"),
            ("timeout_seconds = 30", "timeout_seconds = 0"),
            ("page_size = 100", "page_size = -1"),
            ("https://opendata.infrabel.be", "https://example.org"),
            ("provisional", "confirmed"),
            ('period = "month"', 'period = "date"'),
            ("[download]", "[broken"),
            ("[download]", 'password = "synthetic"\n[download]'),
        ]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "invalid.toml"
            for old, new in changes:
                with self.subTest(old=old):
                    path.write_text(text.replace(old, new, 1), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_config(path)

    def test_config_error_exit(self):
        with patch("ingestion.__main__.load_config", side_effect=FileNotFoundError):
            code, out, err = cli("plan", "--source", *CASES[0])
        self.assertEqual((code, out), (1, ""))
        self.assertIn("sources.toml", err)

    def test_help(self):
        for args in [("--help",), ("plan", "--help")]:
            code, out, err = cli(*args)
            self.assertEqual((code, err), (0, ""))
            self.assertIn("plan", out)

    def test_invalid_arguments(self):
        for args in [
            "", "plan", "fetch", "plan --source unknown --month 2025-01",
            "plan --source national", "plan --source points --month 2025-01",
            "plan --source daily --snapshot 2026-12-25",
            "plan --source historical --date 2025-01-01",
            "plan --source historical --month 2025-01 --date 2025-01-01",
            "plan --source national --month 2025-01 --month 2025-02",
            "plan --source national --source historical --month 2025-01",
            "plan --source national --mon 2025-01",
        ]:
            with self.subTest(args=args):
                code, out, err = cli(*args.split())
                self.assertEqual((code, out), (2, ""))
                self.assertIn("error:", err)

    def test_calendar(self):
        for month in ["2025-00", "2025-13", "2025-1", "0000-01", "2025-01-01"]:
            self.assertEqual(cli("plan", "--source", "historical", "--month", month)[0], 2)
        for day in ["2025-02-29", "20250101", "2025-04-31", "2025-1-01"]:
            self.assertEqual(cli("plan", "--source", "daily", "--date", day)[0], 2)
        self.assertEqual(cli("plan", "--source", "daily", "--date", "2024-02-29")[0], 0)

    def test_four_manifest_plans(self):
        for source, option, period in CASES:
            with self.subTest(source=source):
                code, out, err = cli("plan", "--source", source, option, period)
                self.assertEqual((code, err), (0, ""))
                doc = json.loads(out)
                self.assertEqual(doc["manifest_version"], 1)
                self.assertEqual(doc["status"], "planned")
                self.assertIsNone(doc["acquisition"])
                self.assertEqual(doc["plan"]["source_id"], source)
                self.assertEqual(doc["plan"]["requested_period"],
                                 {"kind": option[2:], "value": period})
                encoded = json.dumps(doc["plan"], sort_keys=True, separators=(",", ":"))
                self.assertEqual(doc["plan_sha256"], hashlib.sha256(encoded.encode()).hexdigest())

    def test_plan_replay_and_period_change(self):
        args = ("plan", "--source", "historical", "--month")
        first = cli(*args, "2025-01")[1]
        self.assertEqual(first, cli(*args, "2025-01")[1])
        self.assertNotEqual(json.loads(first)["plan_sha256"],
                            json.loads(cli(*args, "2025-02")[1])["plan_sha256"])

    def test_offline_entry_point(self):
        # Install guards before importing the package, isolated from this process.
        guard = """
import sys, runpy
def audit(event, args):
    if event.startswith("socket.") or event in ("subprocess.Popen", "os.system"):
        raise RuntimeError(event)
    if event == "open" and str(args[0]).endswith(".env"):
        raise RuntimeError("unexpected .env access")
    if event == "import" and args[0].startswith("psycopg"):
        raise RuntimeError("unexpected database driver")
sys.addaudithook(audit)
runpy.run_module("ingestion", run_name="__main__")
"""
        for case in CASES:
            result = subprocess.run(
                [sys.executable, "-B", "-c", guard, "plan", "--source", *case],
                capture_output=True, text=True, cwd=CONFIG.parents[1],
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"], "planned")
