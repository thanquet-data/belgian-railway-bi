"""Synthetic checks. No production connections, downloads or dbt invocations."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from ingestion.readers import historical_columns
from scripts import monthly as m


class MonthlyTests(unittest.TestCase):
    def setUp(self):
        state = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(m, "STATE", state))
        self.rows = [(s, "2099-01", s, None, "a"*64, "b"*64, 1) for s in m.SOURCES]

    def test_existing_month_sealed(self):
        with patch.object(m, "fetch") as fetch:
            for mode in ("inspect", "stage", "review", "publish"):
                with self.assertRaises(ValueError):
                    m.run("2025-01", mode, None)
            fetch.assert_not_called()

    def test_unknown_period_blocked(self):
        with self.assertRaises(ValueError):
            m.run("2099-13", "stage", None)
        with self.assertRaises(ValueError):
            m.stage("2099-01")

    def test_approval_binds_both_versions(self):
        changed = [self.rows[0], (*self.rows[1][:-1], 2)]
        with patch.object(m, "connect") as db:
            with self.assertRaises(ValueError):
                m.publish("2099-01", changed, m.token(self.rows))
            db.assert_not_called()

    def test_changed_prefix_cannot_trigger_full_transfer(self):
        with (patch.object(m, "approved", return_value={"versions": []}),
              patch.object(m, "inspect_prefix", return_value=({}, {}, {"prefix": "changed"})),
              patch.object(m, "fetch") as fetch):
            with self.assertRaisesRegex(ValueError, "Unreviewed"):
                m.stage("2099-01")
            fetch.assert_not_called()

    def test_check_only(self):
        with patch.object(m, "final") as final, patch.object(m, "reconcile"), patch.object(m, "publish") as pub:
            m.run("2099-01", "check", None)
            final.assert_called_once_with("2099-01")
            pub.assert_not_called()

    def test_reuse_staged(self):
        m.record(m.STATE/"2099-01-staged.json", {"ids": {"national": "synthetic"}})
        with patch.object(m, "fetch") as fetch:
            self.assertEqual(m.stage("2099-01"), {"national": "synthetic"})
            fetch.assert_not_called()

    def test_failed_build_resume_and_replay(self):
        with (patch.object(m, "evidence", return_value=self.rows),
              patch.object(m, "reconcile"), patch.object(m, "publish"),
              patch.object(m, "final") as final, patch.object(m.subprocess, "run") as call):
            args = ("2099-01", "publish", m.token(self.rows))
            call.side_effect = RuntimeError("synthetic build failure")
            with self.assertRaises(RuntimeError):
                m.run(*args)
            final.assert_not_called()
            call.side_effect = None
            m.run(*args)
            m.run(*args)
            self.assertEqual(sum("build" in c.args[0] for c in call.call_args_list), 2)
            self.assertEqual(final.call_count, 2)

    def test_reviewed_contract(self):
        config = m.STATE/"months.toml"
        with patch("ingestion.months.CONFIG", config):
            config.write_text('[months."2099-01"]\ncolumns=22')
            self.assertIn("OP1_COD", historical_columns("2099-01"))
            config.write_text('[months."2099-01"]\ncolumns=23')
            with self.assertRaises(ValueError):
                historical_columns("2099-01")
