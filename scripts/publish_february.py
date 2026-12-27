"""One-time owner release of the five reviewed versions. No downloads or loads."""
import argparse
from time import monotonic

from ingestion.database import ROOT, connect
from ingestion.reconcile_month import JANUARY

SQL = ROOT / "sql/raw"


def publish():
    start = monotonic()
    with connect(admin=True, target="main") as db, db.transaction():
        q = db.execute
        if q("select current_database(),current_user,to_regclass('raw.approved_version')").fetchone() != (
                "railway_bi", "railway_admin", None):
            raise ValueError("Unexpected target or registry already deployed")
        q("""lock table raw.batch,raw.batch_file,raw.ingestion_run,raw.historical_calls,
                  raw.national_monthly,raw.operational_points in share mode nowait""")
        q("lock table raw.current_batch in access exclusive mode nowait")
        active = """select source,period,batch_id::text,fingerprint from raw.current_batch
                    join raw.batch using(source,period,batch_id,scope) order by source,period"""
        if q(active).fetchall() != JANUARY:
            raise ValueError("Unexpected prior selection")
        for script in ("003_monthly_approvals.sql","005_february_request.sql","004_publish_month.sql"):
            q((SQL/script).read_text("utf8"))
        expected = JANUARY + q("""select source,period,id::text,fingerprint
                                  from pg_temp.release_request""").fetchall()
        current = q(active).fetchall()
        if len(current)!=5 or current!=sorted(expected):
            raise ValueError("Pointer drift")
        if q("""select count(*) from raw.current_batch c join raw.batch b using(batch_id)
                join raw.approved_version a using(batch_id)
                where a.fingerprint=b.fingerprint and a.approved_rows=b.row_count
                and c.scope='full'""").fetchone() != (5,):
            raise ValueError("Registry evidence differs")
        if q("""select has_table_privilege('railway_ingest','raw.current_batch','INSERT,DELETE'),
                has_column_privilege('railway_ingest','raw.current_batch','batch_id','UPDATE'),
                has_table_privilege('railway_ingest','raw.approved_version','INSERT,UPDATE,DELETE'),
                (select count(*) from pg_constraint where conrelid='raw.current_batch'::regclass
                 and contype='f' and convalidated),
                (select count(*) from raw.active_historical_calls),
                (select count(*) from raw.active_national_monthly),
                (select count(*) from raw.active_operational_points)""").fetchone() != (
                False,False,False,2,3487225,2,1359):
            raise ValueError("Unexpected grants, foreign keys or volumes")
    print("Committed", current, round(monotonic()-start,3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--publish-2025-02", action="store_true", required=True)
    parser.parse_args()
    publish()
