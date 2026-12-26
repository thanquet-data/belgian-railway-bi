"""Local PostgreSQL targets. Never accept a database name from the CLI."""
import secrets
from pathlib import Path

import psycopg
from psycopg import sql

ROOT = Path(__file__).resolve().parents[1]
DB = "railway_ingestion_test"
TARGETS = {'test': DB, 'main': 'railway_bi'}
ENV = ROOT / ".env"


def connect(*, admin=False, maintenance=False, target='test'):
    settings = dict(line.split("=", 1) for line in ENV.read_text("utf8").splitlines()
                    if line.startswith("RAILWAY_") and "=" in line)
    password = settings.get("RAILWAY_DB_PASSWORD" if admin else "RAILWAY_INGEST_PASSWORD")
    if not password:
        raise ValueError("Missing pilot credentials in .env")
    return psycopg.connect(host="127.0.0.1", port=5432, connect_timeout=5,
                           user="railway_admin" if admin else "railway_ingest",
                           dbname="postgres" if maintenance else TARGETS[target], password=password,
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


def deploy_main():
    """Only add raw to the existing main database. No bootstrap fallback."""
    with connect(target="main", admin=True) as db, db.transaction():
        if db.execute("""SELECT current_database(), current_user, to_regnamespace('raw'),
            to_regnamespace('lab'), EXISTS (SELECT FROM pg_roles WHERE rolname='railway_ingest'
            AND rolcanlogin AND NOT rolsuper AND NOT rolcreatedb AND NOT rolcreaterole)""").fetchone() != (
                "railway_bi", "railway_admin", None, "lab", True):
            raise ValueError("Unexpected database, role or schema state")
        db.execute("SET LOCAL railway.deploy_target = 'railway_bi'")
        db.execute((ROOT / "sql/raw/001_raw.sql").read_text("utf8"))
        # No active historical pointer can be inserted or selected during M3-F.
        db.execute("ALTER TABLE raw.current_batch ADD CONSTRAINT historical_hold CHECK (source <> 'historical')")
    print("Committed railway_bi.raw with historical publication disabled")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--target", choices=TARGETS, required=True)
    parser.add_argument("--deploy-raw", action="store_true")
    args = parser.parse_args()
    if (args.target == "main") != args.deploy_raw:
        parser.error("Use --target main --deploy-raw or --target test for a new pilot")
    try:
        deploy_main() if args.target == 'main' else setup()
    except psycopg.Error as error:
        raise SystemExit(f"Setup failed: {type(error).__name__} {error.sqlstate}") from None
