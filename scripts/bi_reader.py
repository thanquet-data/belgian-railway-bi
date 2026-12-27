"""Bootstrap once with approval, then check effective permissions after each build."""
import argparse
import secrets
import subprocess

import psycopg
from psycopg import sql

from ingestion.database import ROOT, connect

SECRET = ROOT / ".env.reader"
TABLES = {"dim_month", "dim_date", "dim_point", "dim_relation",
          "fct_observations", "fct_national_monthly"}


def create():
    if SECRET.exists() or subprocess.run(
        ["git", "check-ignore", "-q", SECRET.name], cwd=ROOT
    ).returncode:
        raise SystemExit("Stop: credential file exists or is not ignored.")
    with connect(admin=True, target="main") as db, db.transaction():
        if db.execute("""select current_database(),current_user,
                to_regrole('railway_bi_reader')""").fetchone() != (
                "railway_bi", "railway_admin", None):
            raise SystemExit("Unexpected database, owner or existing role.")
        owned = db.execute("""select tablename,tableowner from pg_tables
                             where schemaname='analytics_marts'""").fetchall()
        if set(owned) != {(name, "railway_dbt") for name in TABLES}:
            raise SystemExit("Review current mart inventory first.")
        password = secrets.token_urlsafe(32)
        verifier = db.pgconn.encrypt_password(password.encode(), b"railway_bi_reader",
                                              b"scram-sha-256").decode()
        db.execute(sql.SQL("""create role railway_bi_reader login noinherit nosuperuser
            nocreatedb nocreaterole noreplication nobypassrls password {}""")
            .format(sql.Literal(verifier)))
        db.execute("""
            grant connect on database railway_bi to railway_bi_reader;
            grant usage on schema analytics_marts to railway_bi_reader;
            grant select on all tables in schema analytics_marts to railway_bi_reader;
            alter default privileges for role railway_dbt in schema analytics_marts
                grant select on tables to railway_bi_reader;
        """)
        with SECRET.open("x", encoding="ascii") as file:
            file.write("RAILWAY_BI_READER_PASSWORD=" + password + "\n")


def check():
    password = SECRET.read_text("ascii").strip().split("=", 1)[1]
    with psycopg.connect(host="127.0.0.1", dbname="railway_bi", user="railway_bi_reader",
                         password=password, connect_timeout=5) as db:
        db.execute("set transaction read only")
        unsafe = db.execute("""
            select nspname from pg_namespace
            where nspname in ('raw','lab','analytics','analytics_intermediate','analytics_marts')
            and (has_schema_privilege(oid,'CREATE') or
                 has_schema_privilege(oid,'USAGE') <> (nspname='analytics_marts'))
            union all
            select relname from pg_class where relnamespace='analytics_marts'::regnamespace
                and relkind in ('r','v','m','p') and
                (has_table_privilege(oid,'INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER,MAINTAIN')
                 or has_any_column_privilege(oid,'INSERT,UPDATE,REFERENCES'))
            union all
            select rolname from pg_roles where rolname=current_user
              and (rolsuper or rolcreatedb or rolcreaterole or rolreplication or rolbypassrls)
        """).fetchall()
        if unsafe:
            raise SystemExit(f"Unexpected privileges: {unsafe}")
        if not db.execute("""select exists (
            select from pg_default_acl d cross join lateral aclexplode(d.defaclacl) a
            where defaclrole='railway_dbt'::regrole and defaclobjtype='r'
              and defaclnamespace='analytics_marts'::regnamespace
              and a.grantee=current_user::regrole and a.privilege_type='SELECT'
        )""").fetchone()[0]:
            raise SystemExit("Missing SELECT default for future dbt tables")
        for name in sorted(TABLES):
            query = sql.SQL("select count(*) from analytics_marts.{}").format(sql.Identifier(name))
            print(name, db.execute(query).fetchone()[0])
        for table in ("raw.active_historical_calls", "lab.train_stop_observations"):
            try:
                with db.transaction():
                    db.execute(sql.SQL("select * from {} limit 0").format(
                        sql.Identifier(*table.split("."))))
            except psycopg.errors.InsufficientPrivilege:
                print("Access denied as expected", table)
            else:
                raise SystemExit("Unexpected access to " + table)
        print("No mart write privileges or protected schema access.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--create", action="store_true", help="One-time approved bootstrap")
    try:
        if parser.parse_args().create:
            create()
        check()
    except psycopg.Error as error:
        raise SystemExit(f"Reader check failed: {type(error).__name__} {error.sqlstate}") from None
