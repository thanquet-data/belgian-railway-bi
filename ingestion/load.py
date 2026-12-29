"""One immutable version per source, period, scope and ordered set of bytes."""
import time
from uuid import uuid4

from psycopg import sql
from psycopg.types.json import Jsonb
from psycopg.rows import dict_row

from .database import TARGETS, ROOT
from .inputs import Batch, check_publication
from .readers import historical_columns, csv_records
from .validate import digest
from .months import approved

TABLES = {"historical": "historical_calls", "national": "national_monthly",
          "points": "operational_points"}


def guard(db, target):
    if db.execute("SELECT current_database(),current_user").fetchone() != (TARGETS[target], "railway_ingest"):
        raise ValueError("Wrong target database or role")


def check_file(part):
    if digest(part.path) != part.sha:
        raise ValueError("Archive SHA-256 mismatch")


def copy_rows(db, batch: Batch, batch_id, table):
    """Stream CSV rows or one bounded JSON page per COPY row."""
    if batch.source == "historical":
        db.execute(sql.SQL("CREATE TEMP TABLE incoming (LIKE {}) ON COMMIT DROP").format(table))
        columns = historical_columns(batch.period)
        names = sql.SQL(",").join(sql.Identifier(k.lower()) for k in columns)
        query = sql.SQL("COPY pg_temp.incoming (batch_id,part,row_no,{}) FROM STDIN").format(names)
        with db.cursor().copy(query) as copy:
            for number, part in enumerate(batch.parts, 1):
                info = {}
                for pos, values in enumerate(csv_records(part.path, batch.scope == "partial", info, batch.period), 1):
                    fields = dict(zip(info["columns"], values, strict=True))
                    copy.write_row((batch_id, number, pos, *(fields[k] for k in columns)))
        db.execute(sql.SQL("INSERT INTO {} SELECT * FROM pg_temp.incoming").format(table))
    else:
        # Send original JSON text. PostgreSQL parses decimals without Python floats.
        db.execute("CREATE TEMP TABLE incoming (part int, page jsonb) ON COMMIT DROP")
        with db.cursor().copy("COPY pg_temp.incoming FROM STDIN") as copy:
            for number, part in enumerate(batch.parts, 1):
                copy.write_row((number, part.path.read_text("utf8")))
        db.execute(sql.SQL("""
            INSERT INTO {} SELECT %s, part, position, item FROM pg_temp.incoming
            CROSS JOIN LATERAL jsonb_array_elements(page->'results')
                WITH ORDINALITY AS records(item,position)
        """).format(table), (batch_id,))
    db.execute("DROP TABLE pg_temp.incoming")
    for part in batch.parts:
        check_file(part)


def transfer(db, batch: Batch, publish: bool):
    """Serialize a single period. A competing writer can retry after commit."""
    key = (batch.source, batch.period)
    locked = db.execute("SELECT pg_try_advisory_xact_lock(hashtextextended(%s,0))",
                        ("/".join(key),)).fetchone()[0]
    if not locked:
        raise RuntimeError("Busy period. Retry later")
    table = sql.Identifier("raw", TABLES[batch.source])
    identity = (*key, batch.scope, batch.fingerprint)
    previous = db.execute("""
        SELECT batch_id,row_count,contract_version FROM raw.batch
        WHERE source=%s AND period=%s AND scope=%s AND fingerprint=%s
    """, identity).fetchone()
    expected = []
    for index, part in enumerate(batch.parts, 1):
        check_file(part)
        expected.append((index, part.sha, part.count))
    if previous:
        batch_id, count, version = previous
        if count != batch.count or version != 1:
            raise ValueError("Incompatible stored version")
    else:
        batch_id = uuid4()
        db.execute("""INSERT INTO raw.batch
            (batch_id,source,period,scope,fingerprint,contract_version,row_count)
            VALUES (%s,%s,%s,%s,%s,1,%s)""", (batch_id, *identity, batch.count))
        for index, part in enumerate(batch.parts, 1):
            db.execute("INSERT INTO raw.batch_file VALUES (%s,%s,%s,%s,%s)",
                       (batch_id, index, part.path.relative_to(ROOT).as_posix(), part.sha, part.count))
        copy_rows(db, batch, batch_id, table)

    files = db.execute("""SELECT part,sha256,row_count FROM raw.batch_file
                          WHERE batch_id=%s ORDER BY part""", (batch_id,)).fetchall()
    counts = db.execute(sql.SQL("""
        SELECT part,count(*),min(row_no),max(row_no) FROM {}
        WHERE batch_id=%s GROUP BY part ORDER BY part
    """).format(table), (batch_id,)).fetchall()
    if files != expected or counts != [(i,n,1,n) for i,_,n in expected]:
        raise ValueError("Part hashes, counts or record positions differ")
    if publish:
        db.execute("""INSERT INTO raw.current_batch (source,period,batch_id)
            VALUES (%s,%s,%s) ON CONFLICT (source,period)
            DO UPDATE SET batch_id=excluded.batch_id""", (*key, batch_id))
    return batch_id, 0 if previous else batch.count


def load(db, batch: Batch, publish=False, *, target='test') -> dict:
    """Log the attempt independently. Commit rows, pointer and success together."""
    guard(db, target)
    if target == "main":
        if publish:
            raise ValueError("Main publication requires a reviewed SQL migration")
        if batch.scope != "full" or batch.report.get("status") != "checked":
            raise ValueError("Outside approved main scope")
        if batch.source == "points":
            if batch.period != "2026-12-26":
                raise ValueError("Unapproved snapshot")
        else:
            approved(batch.period, "load")
            if (batch.report.get("requested_period") != batch.period
                    or batch.report.get("source") != batch.source
                    or not batch.report.get("complete_batch")
                    or (batch.source == "historical" and not batch.report.get("prefix_verified"))):
                raise ValueError("Monthly evidence mismatch")
    started = time.monotonic()
    run = uuid4()
    db.execute("""INSERT INTO raw.ingestion_run
        (run_id,source,period,manifest_path,manifest_sha256,validation,status)
        VALUES (%s,%s,%s,%s,%s,%s,'running')""",
        (run,batch.source,batch.period,batch.manifest,batch.report["manifest_sha256"],
         Jsonb(batch.report)))
    try:
        check_publication(batch, publish)
        with db.transaction():
            batch_id, inserted = transfer(db, batch, publish)
            outcome = "loaded" if inserted else "replayed"
            db.execute("""UPDATE raw.ingestion_run SET status=%s,finished_at=clock_timestamp(),
                inserted_rows=%s,batch_id=%s WHERE run_id=%s""", (outcome, inserted, batch_id, run))
    except Exception as error:
        db.execute("""UPDATE raw.ingestion_run SET status='failed',finished_at=clock_timestamp(),
            error_category=%s WHERE run_id=%s AND status='running'""", (type(error).__name__,run))
        raise
    return dict(run_id=str(run),batch_id=str(batch_id),status=outcome,source=batch.source,
                scope=batch.scope,rows=batch.count,inserted=inserted,publish_requested=publish,
                seconds=round(time.monotonic()-started,4))


def status(db, source, period, *, target='test'):
    guard(db, target)
    with db.cursor(row_factory=dict_row) as cursor:
        cursor.execute("""
            SELECT r.run_id,r.started_at,r.status,r.error_category,r.inserted_rows,
                   b.batch_id,b.scope,b.row_count, c.batch_id IS NOT NULL AS active
            FROM raw.ingestion_run r LEFT JOIN raw.batch b USING(batch_id)
            LEFT JOIN raw.current_batch c ON c.batch_id=b.batch_id
            WHERE r.source=%s AND r.period=%s ORDER BY r.started_at DESC LIMIT 50
        """, (source,period))
        return cursor.fetchall()
