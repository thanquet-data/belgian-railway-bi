"""Check effective privileges as railway_dbt with no DDL or data changes."""
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
VIEWS = {"active_historical_calls": 1965004, "active_national_monthly": 1,
         "active_operational_points": 1359}
SCHEMAS = {"analytics", "analytics_intermediate", "analytics_marts"}


def require(ok, label):
    if not ok:
        raise SystemExit(f"Unexpected result: {label}")
    print(f"OK {label}")


def check():
    password = (ROOT / ".env.dbt").read_text("ascii").strip().split("=", 1)[1]
    with psycopg2.connect(host="127.0.0.1", port=5432, dbname="railway_bi",
                          user="railway_dbt", password=password, connect_timeout=5,
                          options="-c default_transaction_read_only=on") as db, db.cursor() as cur:
        cur.execute("""SELECT current_database(), current_user, current_setting('transaction_read_only'),
            rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls,
            has_database_privilege(current_database(),'CREATE'),
            has_schema_privilege('lab','USAGE'), has_schema_privilege('raw','USAGE')
            FROM pg_roles WHERE rolname=current_user""")
        require(cur.fetchone() == ("railway_bi","railway_dbt","on",False,False,False,True),
                "role, database, no administrative privileges, lab excluded")
        cur.execute("""SELECT nspname FROM pg_namespace WHERE nspname !~ '^pg_'
            AND has_schema_privilege(oid,'CREATE') AND has_schema_privilege(oid,'USAGE')""")
        require({r[0] for r in cur} == SCHEMAS, "only three writable application schemas")
        cur.execute("""SELECT relname, has_any_column_privilege(oid,'SELECT'),
            has_any_column_privilege(oid,'INSERT,UPDATE,REFERENCES') OR
            has_table_privilege(oid,'DELETE,TRUNCATE,TRIGGER')
            FROM pg_class WHERE relnamespace='raw'::regnamespace AND relkind IN ('r','v','p','m')""")
        grants = cur.fetchall()
        require({n for n,read,_ in grants if read} == set(VIEWS) and not any(w for _,_,w in grants),
                f"{len(grants)} raw relations, only active views readable, no write grants")
        for view, expected in VIEWS.items():
            cur.execute(f"SELECT count(*) FROM raw.{view}")
            require(cur.fetchone()[0] == expected, f"{view} {expected}")
        # EXPLAIN without ANALYZE only plans. The transaction is also read-only.
        cur.execute("SAVEPOINT privilege_probe")
        try:
            cur.execute("EXPLAIN UPDATE raw.historical_calls SET train_no=train_no WHERE false")
        except psycopg2.errors.InsufficientPrivilege:
            cur.execute("ROLLBACK TO SAVEPOINT privilege_probe")
            print("OK UPDATE planning refused (42501)")
        else:
            raise SystemExit("Unexpected permission to plan UPDATE")
        cur.execute("""SELECT count(*) FROM pg_class WHERE relnamespace IN
            ('analytics'::regnamespace, 'analytics_intermediate'::regnamespace,
             'analytics_marts'::regnamespace)""")
        print("Analytical relations:", cur.fetchone()[0])


if __name__ == "__main__":
    check()
