"""One-time owner bootstrap. Run from the repository root with the ingestion venv."""
import secrets
import subprocess

import psycopg
from psycopg import sql

from ingestion.database import ROOT, connect

SECRET = ROOT / ".env.dbt"
PROFILE = ROOT / ".dbt-local" / "profiles.yml"


def setup():
    """Never adopt an existing role, schema, credential or profile."""
    for path in (SECRET, PROFILE):
        if path.exists() or subprocess.run(
            ["git", "check-ignore", "-q", path.relative_to(ROOT).as_posix()], cwd=ROOT
        ).returncode != 0:
            raise SystemExit("Local files already exist or are not ignored. Stop and inspect.")
    with connect(admin=True, target="main") as db, db.transaction():
        state = db.execute("""SELECT current_database(), current_user, to_regrole('railway_dbt'),
            to_regnamespace('analytics'), to_regnamespace('analytics_intermediate'),
            to_regnamespace('analytics_marts')""").fetchone()
        if state != ("railway_bi", "railway_admin", None, None, None, None):
            raise SystemExit("Unexpected owner, database, existing role or schema")
        password = secrets.token_urlsafe(32)
        verifier = db.pgconn.encrypt_password(password.encode(), b"railway_dbt",
                                              b"scram-sha-256").decode()
        db.execute(sql.SQL("""CREATE ROLE railway_dbt LOGIN NOINHERIT NOSUPERUSER
            NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD {}""")
            .format(sql.Literal(verifier)))
        db.execute("""
            GRANT CONNECT ON DATABASE railway_bi TO railway_dbt;
            GRANT USAGE ON SCHEMA raw TO railway_dbt;
            GRANT SELECT ON raw.active_historical_calls, raw.active_national_monthly,
                raw.active_operational_points TO railway_dbt;
            CREATE SCHEMA analytics;
            CREATE SCHEMA analytics_intermediate;
            CREATE SCHEMA analytics_marts;
            GRANT USAGE, CREATE ON SCHEMA analytics, analytics_intermediate,
                analytics_marts TO railway_dbt;
        """)
        PROFILE.parent.mkdir(exist_ok=True)
        with PROFILE.open("xb") as file:
            file.write((ROOT / "dbt/profiles.example.yml").read_bytes())
        with SECRET.open("x", encoding="ascii") as file:
            file.write("DBT_ENV_SECRET_RAILWAY_PASSWORD=" + password + "\n")
    print("Committed railway_dbt grants and three analytical schemas")


if __name__ == "__main__":
    try:
        setup()
    except psycopg.Error as error:
        raise SystemExit(f"Setup failed: {type(error).__name__} {error.sqlstate}") from None
