"""Synthetic fixtures only. Every test rolls back its surrounding transaction."""
import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

import psycopg

from ingestion.database import ROOT, connect
from ingestion.inputs import Batch, Part
from ingestion.load import load, status
from ingestion.validate import digest


class PilotTests(unittest.TestCase):
    def setUp(self):
        self.db = self.enterContext(connect())
        self.assertEqual(self.db.execute("SELECT current_database()").fetchone(), ("railway_ingestion_test",))
        self.enterContext(self.db.transaction(force_rollback=True))
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory(dir=ROOT)))
        self.batch = self.fixture("a")

    def fixture(self, label):
        path = self.folder / (label + ".json")
        path.write_text(json.dumps({"results": [{"id": "007", "label": label}]}))
        sha = digest(path)
        return Batch("national","2099-12","full","synthetic",{"manifest_sha256": sha},
                     (Part(path,sha,1),))

    def scalar(self, query):
        return self.db.execute(query).fetchone()[0]

    def test_versions_replay_and_selection(self):
        first = load(self.db, self.batch, True)
        self.assertEqual(first["inserted"], 1)
        self.assertEqual(load(self.db, self.batch)["inserted"], 0)
        second = self.fixture("b")
        load(self.db, second)
        current = """SELECT payload->>'label' FROM raw.active_national_monthly
            JOIN raw.batch USING(batch_id) WHERE period='2099-12'"""
        self.assertEqual(self.scalar(current), "a")
        load(self.db, second, True)
        self.assertEqual(self.scalar(current), "b")
        self.assertEqual(self.scalar("""SELECT count(*) FROM raw.national_monthly
            JOIN raw.batch USING(batch_id) WHERE period='2099-12'"""), 2)

    def test_partial_refused_by_python_and_sql(self):
        sample = replace(self.batch, scope="partial")
        with self.assertRaises(ValueError):
            load(self.db, sample, True)
        result = load(self.db, sample)
        with self.assertRaises(psycopg.errors.ForeignKeyViolation), self.db.transaction():
            self.db.execute("""INSERT INTO raw.current_batch(source,period,batch_id)
                VALUES ('national','2099-12',%s)""", (result["batch_id"],))

    def test_corruption(self):
        self.batch.parts[0].path.write_bytes(b"corrupt")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            load(self.db, self.batch)
        self.assertEqual(status(self.db,"national","2099-12")[0]["status"], "failed")

    def test_rollback_after_insert(self):
        load(self.db, self.batch, True)
        other = self.fixture("b")
        bad = replace(other, parts=(replace(other.parts[0], count=2),))
        with self.assertRaisesRegex(ValueError, "counts"):
            load(self.db, bad, True)
        self.assertEqual(self.scalar("""SELECT count(*) FROM raw.national_monthly
            JOIN raw.batch USING(batch_id) WHERE period='2099-12'"""), 1)
        self.assertEqual(self.scalar("""SELECT payload->>'label' FROM raw.active_national_monthly
            JOIN raw.batch USING(batch_id) WHERE period='2099-12'"""), "a")

    def test_copy_failure(self):
        path = self.batch.parts[0].path
        path.write_bytes(b"{")
        bad = replace(self.batch, parts=(Part(path,digest(path),1),))
        with self.assertRaises(psycopg.DataError):
            load(self.db, bad)
        self.assertEqual(self.scalar("SELECT count(*) FROM raw.batch WHERE period='2099-12'"), 0)

    def test_concurrent_writer(self):
        with connect() as other, other.transaction(force_rollback=True):
            self.assertEqual(other.execute("SELECT current_database()").fetchone(), ("railway_ingestion_test",))
            load(other, self.batch)
            with self.assertRaisesRegex(RuntimeError, "Busy"):
                load(self.db, self.batch)
        self.assertEqual(load(self.db, self.batch)["inserted"], 1)

    def test_restricted_role(self):
        self.assertFalse(self.scalar("SELECT has_table_privilege('raw.batch','DELETE')"))
        self.assertFalse(self.scalar("SELECT has_schema_privilege('raw','CREATE')"))
        self.assertFalse(self.scalar("SELECT has_table_privilege('raw.historical_calls','UPDATE')"))
