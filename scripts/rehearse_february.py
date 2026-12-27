"""Rehearse the two original SQL files on a disposable, offline raw clone only."""
from pathlib import Path
import subprocess
import time

SQL = Path(__file__).resolve().parents[1] / "sql/raw"
DB = ["-U", "railway_admin", "-d", "railway_bi"]


def rehearse():
    start = time.monotonic()
    # No host mounts or published ports. The clone keeps the original database
    # name so the owner checks in the migration run without modifications.
    cid = subprocess.check_output([
        "docker", "run", "--pull=never", "--rm", "-d", "--network=none",
        "-e", "POSTGRES_USER=railway_admin", "-e", "POSTGRES_DB=railway_bi",
        "-e", "POSTGRES_HOST_AUTH_METHOD=trust", "postgres:17.12-bookworm",
        "postgres", "-c", "listen_addresses="
    ], text=True).strip()
    clone = ["docker", "exec", "-i", cid]
    psql = clone + ["psql", "-X", "-v", "ON_ERROR_STOP=1", *DB]

    def execute(statement):
        subprocess.run(psql, input=statement.encode(), check=True)

    try:
        # Wait for the final postgres process, beyond entrypoint initialization.
        for _ in range(90):
            if subprocess.check_output(clone + ["cat", "/proc/1/comm"]).strip() == b"postgres":
                if not subprocess.run(clone + ["pg_isready", *DB], capture_output=True).returncode:
                    break
            time.sleep(1)
        else:
            raise RuntimeError("Clone not ready")
        execute("CREATE ROLE railway_ingest; CREATE ROLE railway_dbt;")
        # Only this read-only dump command addresses the source container.
        with subprocess.Popen(["docker", "compose", "exec", "-T", "db",
                               "pg_dump", *DB, "-n", "raw", "-Fc", "-Z0"],
                              stdout=subprocess.PIPE) as dump:
            subprocess.run(clone + ["pg_restore", "--exit-on-error", *DB],
                           stdin=dump.stdout, check=True)
            if dump.wait():
                raise RuntimeError("Incomplete snapshot")
        print("Clone seconds", round(time.monotonic()-start, 2), flush=True)
        execute("BEGIN; CREATE TEMP TABLE original AS SELECT * FROM raw.current_batch;\n"
                + (SQL/"003_monthly_approvals.sql").read_text("utf8")
                + "\n" + (SQL/"rehearse_february.sql").read_text("utf8")
                + "\n" + (SQL/"005_february_request.sql").read_text("utf8")
                + "\n" + (SQL/"004_publish_month.sql").read_text("utf8")
                + """
        DO $check$
        BEGIN
            IF EXISTS (TABLE original EXCEPT TABLE raw.current_batch)
                OR (SELECT count(*) FROM raw.current_batch) <> 5
                OR (SELECT count(*) FROM raw.approved_version) <> 5
                OR (SELECT count(*) FROM raw.active_historical_calls) <> 3487225
                OR (SELECT count(*) FROM raw.active_national_monthly) <> 2
                OR (SELECT count(*) FROM raw.active_operational_points) <> 1359
            THEN RAISE EXCEPTION 'Clone coexistence check failed'; END IF;
        END $check$;
        SELECT source,period,batch_id FROM raw.current_batch ORDER BY 1,2;
        ROLLBACK;
        SELECT count(*) AS original_pointers, to_regclass('raw.approved_version') IS NULL AS reverted
        FROM raw.current_batch;
        """)
        print("Total rehearsal seconds",round(time.monotonic()-start, 2))
    finally:
        subprocess.run(["docker", "stop", cid], check=True)


if __name__ == "__main__":
    rehearse()
