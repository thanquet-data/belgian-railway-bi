"""Synthetic HTTP responses only. Every test uses an isolated archive."""

import hashlib
import io
import json
import ssl
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from http.client import HTTPResponse
from pathlib import Path
from unittest.mock import Mock, patch

from ingestion.__main__ import main
from ingestion.acquire import TransferError, acquire, retry_seconds
from ingestion.config import load_config
from ingestion.manifest import build_plan

URL = "https://opendata.infrabel.be/synthetic"
BODY = b'{"synthetic":true}\r\n'


def reply(body=BODY, status=200, **headers):
    """Use the standard HTTP parser over a fake socket with controlled framing."""
    header = f"HTTP/1.1 {status} Synthetic\r\n"
    for key, value in headers.items():
        header += f"{key.replace('_', '-')}: {value}\r\n"
    sock = Mock()
    sock.makefile.return_value = io.BytesIO((header + "\r\n").encode() + body)
    result = HTTPResponse(sock)
    result.begin()
    result.read1 = Mock(wraps=result.read1)
    return result


class TransferTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.plan = build_plan(load_config(), "national", "month", "2025-01")["plan"]
        self.plan["download"]["chunk_bytes"] = 4
        self.https = self.enterContext(patch("ingestion.acquire.http.HTTPSConnection"))
        self.conn = self.https.return_value
        self.sleep = self.enterContext(patch("ingestion.acquire.time.sleep"))

    def tearDown(self):
        self.assertEqual(list(self.root.rglob("*.part")), [])

    def fetch(self, *responses, cap=100, prefix=None):
        self.conn.getresponse.side_effect = responses
        return acquire(self.plan, URL, self.root, max_bytes=cap, prefix_bytes=prefix)

    def failure(self, *responses, **kwargs):
        with self.assertRaises(TransferError):
            self.fetch(*responses, **kwargs)
        self.assertFalse(any(p.is_file() for p in self.root.rglob("*")))

    def test_stream_and_manifest(self):
        response = reply(Content_Length=len(BODY))
        doc = self.fetch(response, cap=len(BODY))
        info = doc["acquisition"]
        self.assertEqual(info["sha256"], hashlib.sha256(BODY).hexdigest())
        self.assertEqual((self.root / info["archive_path"]).read_bytes(), BODY)
        self.assertEqual(info["size_bytes"], len(BODY))
        self.assertEqual(info["scope"], "full")
        self.assertEqual(info["attempts"], 1)
        self.assertEqual(info["http_status"], 200)
        self.assertIsNone(info["record_count"])
        self.assertIsNone(info["observed_period"])
        self.assertGreaterEqual(info["duration_seconds"], 0)
        self.assertTrue(all(call.args[0] <= 4 for call in response.read1.call_args_list))
        saved = self.root / "manifests" / (info["run_id"] + ".json")
        self.assertEqual(json.loads(saved.read_bytes()), doc)

    def test_length_preflight(self):
        response = reply(Content_Length=101)
        self.failure(response)
        response.read1.assert_not_called()

    def test_large_generated_stream(self):
        # Generate 8 MiB from one reusable 64 KiB block.
        block = bytes(range(256)) * 256
        self.plan["download"]["max_mib"] = 8  # Only this synthetic fixture.
        self.plan["download"]["chunk_bytes"] = len(block)
        size = len(block) * 128
        response = reply(b"", Content_Length=size)
        response.read1.side_effect = (block for _ in range(128))
        info = self.fetch(response, cap=size)["acquisition"]
        self.assertEqual(info["size_bytes"], size)
        self.assertEqual(response.read1.call_count, 128)
        with (self.root / info["archive_path"]).open("rb") as stream:
            self.assertEqual(hashlib.file_digest(stream, "sha256").hexdigest(), info["sha256"])

    def test_no_retry_on_certificate_failure(self):
        self.conn.connect.side_effect = ssl.SSLCertVerificationError()
        self.failure()
        self.assertEqual(self.conn.connect.call_count, 1)
        self.sleep.assert_not_called()

    def test_redirect_loop(self):
        self.failure(*(reply(status=307, Location="/loop") for _ in range(4)))
        self.assertEqual(self.conn.request.call_count, 4)

    def test_unframed_exact_budget_fails_closed(self):
        self.failure(reply(), cap=len(BODY))

    def test_zero_budget(self):
        with self.assertRaises(ValueError):
            self.fetch(cap=0)
        self.https.assert_not_called()

    def test_configured_cap(self):
        self.failure(cap=5 * 1024**2 + 1)
        self.https.assert_not_called()

    def test_no_length(self):
        self.assertEqual(self.fetch(reply())["acquisition"]["size_bytes"], len(BODY))

    def test_unknown_length_overflow(self):
        response = reply()
        self.failure(response, cap=7)
        self.assertEqual([c.args[0] for c in response.read1.call_args_list], [4, 3])

    def test_aggregate_limit_after_interruption(self):
        second = reply(b"12345", Content_Length=5)
        self.failure(reply(b"123", Content_Length=5), second, cap=7)
        second.read1.assert_not_called()

    def test_restart_counts_discarded_bytes(self):
        info = self.fetch(reply(b"abc", Content_Length=6), reply())["acquisition"]
        self.assertEqual(info["transferred_bytes"], len(BODY) + 3)
        self.assertEqual(info["attempts"], 2)
        self.assertEqual((self.root / info["archive_path"]).read_bytes(), BODY)

    def test_truncated_until_exhausted(self):
        self.failure(*(reply(b"x", Content_Length=8) for _ in range(3)))
        self.assertEqual(self.conn.getresponse.call_count, 3)
        self.assertEqual(self.sleep.call_count, 2)

    def test_chunked_and_truncated_chunk(self):
        self.failure(*(reply(b"4\r\nab", Transfer_Encoding="chunked") for _ in range(3)))
        info = self.fetch(reply(b"3\r\nabc\r\n0\r\n\r\n", Transfer_Encoding="chunked"))["acquisition"]
        self.assertEqual(info["size_bytes"], 3)

    def test_network_retry(self):
        info = self.fetch(ConnectionResetError(), TimeoutError(), reply())["acquisition"]
        self.assertEqual(info["attempts"], 3)
        first, second = self.sleep.call_args_list
        self.assertLess(first.args[0], second.args[0])

    def test_http_retry_after(self):
        doc = self.fetch(reply(status=429, Retry_After=8), reply(status=503), reply())
        self.assertEqual(doc["acquisition"]["attempts"], 3)
        self.assertEqual(self.sleep.call_args_list[0].args[0], 8)
        with patch("ingestion.acquire.time.time", return_value=0):
            self.assertEqual(retry_seconds("Thu, 01 Jan 1970 00:01:00 GMT"), 60)

    def test_deadline_before_retry(self):
        self.failure(reply(status=429, Retry_After=2000))
        self.sleep.assert_not_called()

    def test_deadline_during_body(self):
        response = reply()
        with patch("ingestion.acquire.time.monotonic", side_effect=[0, 0, 0, 0, 0, 1801]):
            self.failure(response)

    def test_permanent_failures(self):
        for item in [reply(status=404), reply(status=403), reply(Content_Type="text/html"),
                     reply(Content_Encoding="gzip"), reply(Content_Length="-1"),
                     reply(status=206), reply(Content_Range="bytes 0-5/99")]:
            self.failure(item)
            item.read1.assert_not_called()
        self.sleep.assert_not_called()

    def test_redirect(self):
        doc = self.fetch(reply(status=302, Location="/final?opaque=abc"), reply())
        self.assertEqual(doc["acquisition"]["final_url"], URL.replace("synthetic", "final"))
        self.assertNotIn("opaque", json.dumps(doc))

    def test_forbidden_redirect(self):
        for target in ["http://opendata.infrabel.be/", "https://invalid.example/",
                       "https://user@opendata.infrabel.be/"]:
            self.failure(reply(status=301, Location=target))
        self.assertEqual(self.https.call_count, 3)

    def test_reuse_and_new_version(self):
        first = self.fetch(reply())["acquisition"]
        path = self.root / first["archive_path"]
        original = path.stat().st_ino
        second = self.fetch(reply())["acquisition"]
        self.assertEqual(first["archive_path"], second["archive_path"])
        self.assertEqual(original, path.stat().st_ino)
        third = self.fetch(reply(b"new"))["acquisition"]
        self.assertNotEqual(first["archive_path"], third["archive_path"])
        self.assertEqual(path.read_bytes(), BODY)
        self.assertEqual(len(list((self.root / "manifests").glob("*.json"))), 3)

    def test_existing_corrupt_archive(self):
        path = self.root / self.fetch(reply())["acquisition"]["archive_path"]
        path.write_bytes(b"synthetic corruption")
        with self.assertRaisesRegex(ValueError, "verification"):
            self.fetch(reply())
        self.assertEqual(path.read_bytes(), b"synthetic corruption")

    def test_paths_rejected(self):
        for bad in ["../escape", "/absolute", "C:\\escape", ".."]:
            self.plan["source_id"] = bad
            with self.assertRaises(ValueError):
                self.fetch()
        self.https.assert_not_called()

    def test_prefix(self):
        doc = self.fetch(reply(b"abc", 206, Content_Range="bytes 0-2/20", Content_Length=3),
                         cap=3, prefix=3)
        self.assertEqual(self.conn.request.call_args.kwargs["headers"]["Range"], "bytes=0-2")
        self.assertEqual(doc["plan"]["scope"], "partial")
        self.assertIn("/partial/", doc["acquisition"]["archive_path"])
        self.assertEqual(doc["acquisition"]["content_range"], "bytes 0-2/20")

    def test_bad_prefix(self):
        for span in ["bytes 1-3/20", "bytes 0-1/20", "bytes 0-2/3", "bytes 0-3/20", ""]:
            self.failure(reply(b"abc", 206, Content_Range=span), prefix=3)
        self.failure(reply(b"abc", 206, Content_Range="bytes 0-2/20", Content_Length=4), prefix=3)
        self.failure(reply(b"abcd", 206, Content_Range="bytes 0-2/20"), prefix=3)
        self.failure(cap=2, prefix=3)

    def test_ignored_prefix(self):
        response = reply(status=200)
        self.failure(response, prefix=4)
        response.read1.assert_not_called()
        self.assertEqual(self.conn.request.call_count, 1)

    def test_cli_guards(self):
        for args in ["historical --month 2025-01 --max-mib 1",
                     "daily --date 2026-12-25 --max-mib 1",
                     "points --snapshot 2026-12-26 --max-mib 1",
                     "national --month 2025-01", "national --month 2025-01 --max-mib 0",
                     "national --month 2025-01 --max-mib 6",
                     "national --month 2025-01 --max-mib 1 --url https://invalid.example"]:
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
                main(["fetch", "--source", *args.split()])
            self.assertEqual(exc.exception.code, 2)
        self.https.assert_not_called()

    def test_cli_national_simulation(self):
        with patch("ingestion.acquire.acquire", return_value={}) as fetch, redirect_stdout(io.StringIO()):
            self.assertEqual(main("fetch --source national --month 2025-01 --max-mib 2".split()), 0)
        self.assertIn("maand%3Ddate%272025-01-01%27", fetch.call_args.args[1])
        self.assertEqual(fetch.call_args.kwargs["max_bytes"], 2 * 1024**2)
