"""Local PostgreSQL pilot only. Never accept a database name from the CLI."""
import secrets
from pathlib import Path

import psycopg
from psycopg import sql

ROOT = Path(__file__).resolve().parents[1]
DB = "railway_ingestion_test"
ENV = ROOT / ".env"


def connect(*, admin=False, maintenance=False):
    settings = dict(line.split("=", 1) for line in ENV.read_text("utf8").splitlines()
                    if line.startswith("RAILWAY_") and "=" in line)
    password = settings.get("RAILWAY_DB_PASSWORD" if admin else "RAILWAY_INGEST_PASSWORD")
    if not password:
        raise ValueError("Missing pilot credentials in .env")
    return psycopg.connect(host="127.0.0.1", port=5432, connect_timeout=5,
                           user="railway_admin" if admin else "railway_ingest",
                           dbname="postgres" if maintenance else DB, password=password,
                           autocommit=True, options="-c search_path=pg_catalog -c lock_timeout=5000")


def setup():
    """One-time bootstrap. Refuse to adopt existing roles or databases."""
    with connect(admin=True, maintenance=True) as db:
        if db.execute("SELECT 1 FROM pg_database WHERE datname=%s", (DB,)).fetchone():
            raise ValueError("Pilot database already exists")
        if db.execute("SELECT 1 FROM pg_roles WHERE rolname='railway_ingest'").fetchone():
            raise ValueError("Role already exists")
        if any(line.startswith("RAILWAY_INGEST_PASSWORD=")
               for line in ENV.read_text("utf8").splitlines()):
            raise ValueError("Ingestion setting already present")
        password = secrets.token_urlsafe(32)
        verifier = db.pgconn.encrypt_password(password.encode(), b"railway_ingest",
                                              b"scram-sha-256").decode()
        with ENV.open("a", encoding="utf8") as file:
            file.write("\nRAILWAY_INGEST_PASSWORD=" + password + "\n")
        db.execute(sql.SQL("CREATE ROLE railway_ingest LOGIN PASSWORD {}").format(
            sql.Literal(verifier)))
        db.execute("CREATE DATABASE railway_ingestion_test TEMPLATE template0")
    with connect(admin=True) as db, db.transaction():
        db.execute((ROOT / "sql/raw/001_raw.sql").read_text("utf8"))
    with connect() as db:
        print(db.execute("SELECT current_database(),current_user,version()").fetchone())


if __name__ == "__main__":
    try:
        setup()
    except psycopg.Error as error:
        raise SystemExit(f"Setup failed: {type(error).__name__} {error.sqlstate}") from None
