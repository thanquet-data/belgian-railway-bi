"""Read-only comparison of selected raw candidates and published 2025 marts."""
import argparse
import calendar

from ingestion.database import ROOT, connect
from scripts.annual_2025 import MONTHS, STATE, record
from scripts.publish_2025 import ACTIVE, BASE, read

SQL = ROOT / "sql/analysis"
EXPECTED = [f"2025-{m:02}" for m in range(1,13)]


def candidates():
    ids = {i: (s, m) for s,m,i,_ in BASE if s != "points"}
    for month in MONTHS:
        for source, uid in read(STATE / (month+"-staged.json"))["ids"].items():
            ids[uid] = (source, month)
    if set(ids.values()) != {(s,m) for m in EXPECTED for s in ("national","historical")}:
        raise ValueError("Missing or repeated source")
    with connect(admin=True,target="main") as db, db.transaction():
        db.execute("set transaction isolation level repeatable read, read only")
        if db.execute(ACTIVE).fetchall() != BASE:
            raise ValueError("Not the pre-publication state")
        calls = db.execute((SQL/"annual_candidates.sql").read_text(),
                           ([i for i in ids if ids[i][0]=="historical"],)).fetchall()
        national = db.execute("""select period,(payload->>'reg')::int,(payload->>'tel')::int,
                (payload->>'reg_neutr')::int from raw.national_monthly join raw.batch using(batch_id)
                where batch_id=any(%s::uuid[]) and payload->>'maand'=period order by period""",
                ([i for i in ids if ids[i][0]=="national"],)).fetchall()
    if [r[0] for r in calls]!=EXPECTED or [r[0] for r in national]!=EXPECTED:
        raise ValueError("Missing month")
    for row, (_,reg,tel,neutral) in zip(calls,national,strict=True):
        if (row[2]!=calendar.monthrange(2025,int(row[0][-2:]))[1] or row[12]
                or not 0 <= reg <= tel or not 0 <= neutral <= tel or not tel):
            raise ValueError(f"Month contract failed: {row[0]}")
        print(row[:9],reg,tel)
    if (calls[0][1:9]!=(1965004,31,1869060,1712336,42052,1869225,1715756,41040)
            or calls[1][1:9]!=(1522221,28,1444750,1295654,42370,1444872,1298469,41499)
            or national[:2]!=[("2025-01",105054,115021,107705),("2025-02",80189,89475,83214)]):
        raise ValueError("Baseline changed")
    record(STATE/"baseline.json",dict(calls=calls,national=national,ids=ids))


def marts():
    expected = read(STATE/"baseline.json")
    with connect(admin=True,target="main") as db, db.transaction():
        db.execute("set transaction isolation level repeatable read, read only")
        if [list(r) for r in db.execute(ACTIVE)] != read(STATE/"publication.json")["active"]:
            raise ValueError("Selection drift")
        db.execute("set local search_path=pg_catalog,analytics_marts")
        calls = db.execute((SQL/"annual_marts.sql").read_text()).fetchall()
        national = db.execute("""select to_char(reporting_month,'YYYY-MM'),reg,tel,reg_neutr,
            reg_ytd,tel_ytd,round(regelmaat_ytd,4)::float from fct_national_monthly
            order by reporting_month""").fetchall()
        if ([list(r[:13]) for r in calls]!=expected["calls"]
                or [list(r[:4]) for r in national]!=expected["national"]):
            raise ValueError("Raw and marts disagree")
        stats = db.execute("""select count(*),count(distinct point_key),count(distinct relation_key),
            min(service_date)::text,max(service_date)::text,max(greatest(real_date_arr,real_date_dep))::text,
            count(*) filter(where real_date_arr>service_date or real_date_dep>service_date),
            count(*) filter(where real_date_arr<service_date or real_date_dep<service_date)
            from fct_observations""").fetchone()
        dst = db.execute("""select service_date::text,count(*),
            count(*) filter(where abs(arrival_gap_seconds)=3600),
            count(*) filter(where abs(departure_gap_seconds)=3600),
            count(*) filter(where 2 in (arrival_planned_hour,departure_planned_hour,arrival_actual_hour,departure_actual_hour))
            from fct_observations where service_date in ('2025-03-30','2025-10-26')
            group by 1 order by 1""").fetchall()
        sizes = db.execute("""select schemaname,sum(pg_total_relation_size(relid))::bigint
            from pg_stat_user_tables group by 1""").fetchall()
        total = db.execute("select pg_database_size(current_database())").fetchone()[0]
        for r in calls:
            print(r)
        print(stats,dst,sizes,total)
        record(STATE/"marts.json",dict(calls=calls,national=national,stats=stats,
                                       dst=dst,sizes=sizes,total=total))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("step", choices=["candidates","marts"])
    if parser.parse_args().step=="candidates":
        candidates()
    else:
        marts()
