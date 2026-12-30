"""Check the SQL projections behind M5-A. Does not execute M or launch Desktop."""
import re

import psycopg
from psycopg import sql

from scripts.bi_reader import ROOT, SECRET, TABLES

# Calendar includes overnight events on 1 January 2026.
EXPECTED = {"dim_month": 13, "dim_date": 366, "dim_point": 1359, "dim_relation": 436,
            "fct_national_monthly": 12, "fct_observations": 22427357}
TYPES = {"Int64.Type": {"int2", "int4", "int8"}, "type logical": {"bool"},
         "type date": {"date"}, "type number": {"numeric", "float8"}, "type text": {"text"}}


def check():
    password = SECRET.read_text("ascii").strip().split("=", 1)[1]
    with psycopg.connect(host="127.0.0.1", port=5432, dbname="railway_bi",
                         user="railway_bi_reader", password=password, connect_timeout=5,
                         options="-c default_transaction_read_only=on") as db:
        db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        print(db.execute("select current_database(), current_user, current_setting('server_version')").fetchone())
        for table in sorted(TABLES):
            code = (ROOT / "powerbi/queries" / (table + ".pq")).read_text("utf8")
            fields = re.findall(r'\{"(\w+)", ([\w. ]+)\}', code)
            source = f'Schema = "analytics_marts", Item = "{table}"'
            if table == "fct_observations":
                names = ", ".join(name for name, _ in fields)
                source = f'[Query = "SELECT {names} FROM analytics_marts.fct_observations"]'
            if not fields or len(dict(fields)) != len(fields) or source not in code:
                raise ValueError(f"Check projection in {table}")
            metadata = dict(db.execute("""select column_name,udt_name from information_schema.columns
                where table_schema='analytics_marts' and table_name=%s""", (table,)).fetchall())
            for name, kind in fields:
                if metadata.get(name) not in TYPES[kind]:
                    raise ValueError((table, name, metadata.get(name), kind))
            query = sql.SQL("select {} from {}").format(
                sql.SQL(", ").join(sql.Identifier(name) for name, _ in fields),
                sql.Identifier("analytics_marts", table))
            # Force every selected column to be read without exporting any values.
            result = db.execute(sql.SQL("select count(*),sum(pg_column_size(t)) from ({}) t")
                                .format(query)).fetchone()
            print(table, len(fields), "of", len(metadata), "columns,", result[0], "rows")
            if result[0] != EXPECTED[table]:
                raise ValueError("Check release volumes before importing")


if __name__ == "__main__":
    check()
