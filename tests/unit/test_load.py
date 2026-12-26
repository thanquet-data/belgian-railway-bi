"""Synthetic load preflight. No database or private files required."""
import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from ingestion.config import load_config
from ingestion.inputs import verified_input, check_publication
from ingestion.manifest import acquired_manifest, build_plan
from ingestion.readers import NATIONAL
from ingestion.validate import digest, validate_manifest


class InputTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        row = dict.fromkeys(NATIONAL, 1)
        row.update(jaar="2099", maand="2099-12", regelmaat=100)
        path = self.root / "page.json"
        path.write_text(json.dumps({"total_count":1,"results":[row]}))
        size, sha = path.stat().st_size, digest(path)
        relative = f"archive/national/2099-12/full/{sha}.json"
        self.archive = self.root / relative
        self.archive.parent.mkdir(parents=True)
        path.rename(self.archive)
        plan = build_plan(load_config(),"national","month","2099-12")["plan"]
        plan["download"].update(max_bytes=1000, prefix_bytes=None)
        doc = acquired_manifest(plan,dict(run_id="sample",scope="full",size_bytes=size,
            transferred_bytes=size,sha256=sha,archive_path=relative,http_status=200,
            content_range=None))
        self.path = self.root / "manifests/sample.json"
        self.path.parent.mkdir()
        self.path.write_text(json.dumps(doc))
        self.report = self.root / "reports/sample.json"
        self.report.parent.mkdir()
        self.report.write_text(json.dumps(validate_manifest(self.path,self.root)))

    def test_digest_order_and_location(self):
        batch = verified_input(self.path,self.root)
        first = batch.parts[0]
        other = replace(first,sha="a"*64)
        self.assertEqual(batch.fingerprint, replace(batch,manifest="new").fingerprint)
        self.assertNotEqual(replace(batch,parts=(first,other)).fingerprint,
                            replace(batch,parts=(other,first)).fingerprint)

    def test_main_requires_explicit_target(self):
        from unittest.mock import Mock
        from ingestion.load import guard
        db = Mock()
        db.execute.return_value.fetchone.return_value = ("railway_bi", "railway_ingest")
        with self.assertRaises(ValueError):
            guard(db, "test")
        guard(db, "main")

    def test_historical_hold(self):
        batch = verified_input(self.path, self.root)
        with self.assertRaises(ValueError):
            check_publication(replace(batch, source="historical"), True)

    def test_main_loader_cannot_publish(self):
        from unittest.mock import Mock
        from ingestion.load import load
        db = Mock()
        db.execute.return_value.fetchone.return_value = ("railway_bi", "railway_ingest")
        with self.assertRaisesRegex(ValueError, "reviewed SQL"):
            load(db, verified_input(self.path,self.root), publish=True, target="main")
        self.assertEqual(db.execute.call_count, 1)

    def test_wrong_report(self):
        self.report.write_text("{}")
        with self.assertRaisesRegex(ValueError,"Saved report"):
            verified_input(self.path,self.root)

    def test_damaged_file(self):
        self.archive.write_bytes(b"broken")
        with self.assertRaisesRegex(ValueError,"Blocked"):
            verified_input(self.path,self.root)

    def test_partial_never_published(self):
        batch = verified_input(self.path,self.root)
        check_publication(batch,True)
        with self.assertRaisesRegex(ValueError,"Partial"):
            check_publication(replace(batch,scope="partial"),True)
