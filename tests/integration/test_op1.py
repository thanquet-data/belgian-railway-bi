"""Synthetic CSV variants on the isolated database. Roll back DDL and data."""
import tempfile
import unittest
from pathlib import Path

from ingestion.database import ROOT, connect
from ingestion.inputs import Batch, Part
from ingestion.load import load
from ingestion.readers import historical_columns
from ingestion.validate import digest


class SchemaTests(unittest.TestCase):
    def test_missing_empty_and_distinct_codes(self):
        with connect(admin=True) as db, db.transaction(force_rollback=True):
            self.assertEqual(db.execute("select current_database()").fetchone()[0],
                             "railway_ingestion_test")
            db.execute((ROOT/"sql/raw/006_op1_cod.sql").read_text())
            db.execute("set local role railway_ingest")
            with tempfile.TemporaryDirectory(dir=ROOT) as folder:
                path = Path(folder)/"synthetic.csv"
                for month, expected in [("2025-08", None), ("2025-09", ""), ("2025-10", "P")]:
                    names = list(reversed(historical_columns(month)))
                    row = {"OP1_COD": expected, "THOP1_COD": "D"}
                    path.write_text(",".join(names)+"\n"+",".join(row.get(k, "") for k in names)+"\n")
                    sha = digest(path)
                    batch = Batch("historical",month,"full","synthetic",{"manifest_sha256":sha},
                                  (Part(path,sha,1),))
                    uid = load(db,batch)["batch_id"]
                    actual = db.execute("select op1_cod,thop1_cod from raw.historical_calls where batch_id=%s",
                                        (uid,)).fetchone()
                    self.assertEqual(actual, (expected, "D"))
