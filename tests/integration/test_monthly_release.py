"""Exercise owner SQL with synthetic records in a disposable, rolled-back schema."""
import calendar
import hashlib
import unittest
from uuid import uuid4

import psycopg
from psycopg.types.json import Jsonb
from ingestion.database import ROOT, connect
from ingestion.reconcile_month import JANUARY


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.db = self.enterContext(connect(admin=True))
        self.q = self.db.execute
        self.assertEqual(self.q("select current_database()").fetchone()[0], "railway_ingestion_test")
        self.enterContext(self.db.transaction(force_rollback=True))
        self.q("set local search_path=pg_catalog,pg_temp")
        ddl = (ROOT/"sql/raw/001_raw.sql").read_text()
        self.q(ddl.split("GRANT USAGE")[0].replace("raw.", "fixture_month.")
               .replace("CREATE SCHEMA raw;", "CREATE SCHEMA fixture_month;"))
        self.q("""create table fixture_month.approved_version(
                    batch_id uuid primary key references fixture_month.batch,
                    fingerprint text, manifest_hash text, approved_rows bigint, previous_id uuid);
                  alter table fixture_month.current_batch add foreign key(batch_id)
                    references fixture_month.approved_version;
                  create temporary table release_request(
                    source text, period text, id uuid, previous_id uuid, fingerprint text,
                    manifest_hash text, n bigint) on commit drop""")
        self.publish = (ROOT/"sql/raw/004_publish_month.sql").read_text().replace("raw.", "fixture_month.")
        point_id = JANUARY[2][2]
        self.q("""insert into fixture_month.batch values (%s,'points','2026-12-26','full',%s,1,1)""",
               (point_id,"a"*64))
        self.q("insert into fixture_month.approved_version(batch_id) values (%s)", (point_id,))
        self.q("""insert into fixture_month.current_batch(source,period,batch_id)
                  values ('points','2026-12-26',%s)""",(point_id,))

    def stage(self, month, source, previous=None, scope="full"):
        uid = uuid4()
        sha = hashlib.sha256(uid.bytes).hexdigest()
        fp = hashlib.sha256(f"1:{sha}\n".encode()).hexdigest()
        days = calendar.monthrange(2025,int(month[-2:]))[1]
        n = days if source=="historical" else 1
        self.q("insert into fixture_month.batch values (%s,%s,%s,%s,%s,1,%s)",
               (uid,source,month,scope,fp,n))
        self.q("insert into fixture_month.batch_file values (%s,1,'synthetic',%s,%s)",(uid,sha,n))
        report = dict(source=source,requested_period=month,sha256=sha,manifest_sha256=sha,
                      scope=scope,status="checked",complete_batch=True,complete_records=n,
                      prefix_verified=True,blocking=False,rejected=0)
        self.q("""insert into fixture_month.ingestion_run
            (run_id,source,period,manifest_path,manifest_sha256,validation,status,batch_id,inserted_rows)
            values (%s,%s,%s,'synthetic',%s,%s,'loaded',%s,%s)""",
            (uuid4(),source,month,sha,Jsonb(report),uid,n))
        if source=="historical":
            self.q("""insert into fixture_month.historical_calls(batch_id,part,row_no,datdep)
                select %s,1,i,to_char(%s::date+i-1,'DDMONYYYY')
                from generate_series(1,%s) as g(i)""",(uid,month+"-01",n))
        else:
            self.q("insert into fixture_month.national_monthly values (%s,1,1,%s)",
                   (uid,Jsonb({"maand":month})))
        self.q("insert into pg_temp.release_request values (%s,%s,%s,%s,%s,%s,%s)",
               (source,month,uid,previous,fp,sha,n))
        return uid

    def test_coexistence_and_revision(self):
        for month in ("2025-01","2025-02"):
            old = self.stage(month,"historical")
            self.stage(month,"national")
            self.q(self.publish)
            self.q("truncate pg_temp.release_request")
        self.assertEqual(self.q("select count(*) from fixture_month.active_historical_calls").fetchone()[0],59)
        self.assertEqual(self.q("select count(*) from fixture_month.active_national_monthly").fetchone()[0],2)
        new = self.stage(month,"historical",old)
        self.q("""insert into pg_temp.release_request
            select c.source,c.period,c.batch_id,c.batch_id,a.fingerprint,a.manifest_hash,1
            from fixture_month.current_batch c join fixture_month.approved_version a using(batch_id)
            where source='national' and period='2025-02'""")
        self.q(self.publish)
        self.assertEqual(self.q("select count(*) from fixture_month.historical_calls").fetchone()[0],87)
        self.assertEqual(self.q("select count(*) from fixture_month.active_historical_calls").fetchone()[0],59)
        self.assertEqual(self.q("select previous_id from fixture_month.approved_version where batch_id=%s",(new,)).fetchone()[0],old)
        with self.assertRaises(psycopg.errors.RaiseException), self.db.transaction():
            self.q(self.publish)  # stale previous version

    def test_reject_partial(self):
        self.stage("2025-02","historical",scope="partial")
        self.stage("2025-02","national")
        with self.assertRaises(psycopg.errors.RaiseException), self.db.transaction():
            self.q(self.publish)
        self.assertEqual(self.q("select count(*) from fixture_month.current_batch").fetchone()[0],1)

    def test_reject_wrong_fingerprint(self):
        self.stage("2025-02","historical")
        self.stage("2025-02","national")
        self.q("update pg_temp.release_request set fingerprint='bad' where source='national'")
        with self.assertRaises(psycopg.errors.RaiseException), self.db.transaction():
            self.q(self.publish)
        self.assertEqual(self.q("select count(*) from fixture_month.current_batch").fetchone()[0],1)
