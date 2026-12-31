"""Compare static report slices with independent SQL on the local marts."""
import json
from collections import Counter
from scripts.export_web import DATA, reader, pool


def check(db):
    web, ops, net = [json.loads((DATA / (name+".json")).read_bytes())
                     for name in ("overview", "operations", "network")]
    sql = db.execute
    direction = ops["pairs"][1][1]
    assert ops["pairs"][1][0] == "EURST"
    months = sql("""
        select month_key%100,count(*),count(distinct service_date),count(distinct point_key),
        count(*) filter(where arrival_eligible),count(*) filter(where arrival_eligible and delay_arr<360),
        count(*) filter(where arrival_eligible and delay_arr>=900),count(*) filter(where departure_eligible),
        count(*) filter(where departure_eligible and delay_dep<360),
        count(*) filter(where departure_eligible and delay_dep>=900),
        sum(delay_arr) filter(where arrival_eligible and delay_arr>0),
        count(*) filter(where arrival_eligible and delay_arr>0)
        from fct_observations where service_date between '2025-01-01' and '2025-12-31'
        group by month_key order by month_key""").fetchall()
    assert len(months) == 12
    for m, calls, days, points, *metrics in months:
        dates = [r[1:] for r in web["days"] if int(r[0][5:7]) == m]
        slices = [r[2:11] for r in ops["days"] if int(r[0][5:7]) == m]
        assert len(dates) == days and web["counts"][m] == points
        assert pool(dates) == pool(slices) == [calls, *metrics]
        assert len({r[2] for r in net["rows"] if r[0] == m}) == points
        print(m, calls, points)
    official = sql("""select tel,reg,reg_neutr,regelmaat::float,regelmaatneutralisatie::float
        from fct_national_monthly where month_key/100=2025 order by month_key""").fetchall()
    assert [list(r) for r in official] == [r[1:] for r in web["national"]]
    tel, reg, neutral = pool(r[:3] for r in official)
    calls, a, ok, bad, d, dok, dbad, sec, pos = pool(r[1:] for r in web["days"])
    result = [calls,len(web["days"]),len(set(r[2] for r in net["rows"])),a,d,
              *[round(v,2) for v in (100*ok/a,100*dok/d,100*bad/a,100*dbad/d,
                                     sec/60/pos,100*reg/tel,100*neutral/tel)]]
    print(result)
    assert result == [22427357,365,676,21322158,21323722,91.65,91.78,2.37,2.32,3.03,91.75,94.22]
    for key, dim, join in [
        ("points","coalesce(longnamefrench,longnamedutch,'Point')||' ['||ptcarid||']'",
         "dim_point using(point_key)"),
        ("relations","relation","dim_relation using(relation_key)")]:
        counts = Counter()
        majors = Counter()
        for m, pair, point, _, n, b in net["rows"]:
            name = net["points"][point][0] if key=="points" else net["pairs"][pair][0]
            counts[name] += n
            majors[name] += b
        expected = sql(f"""select {dim},count(*),count(*) filter(where delay_arr>=900)
            from fct_observations join {join} where arrival_eligible and month_key between 202501 and 202512
            group by 1 order by avg((delay_arr>=900)::int) desc,count(*) desc,1""").fetchall()
        assert all((counts[k],majors[k]) == (n,b) for k,n,b in expected)
        top = sorted((k for k in counts if k and counts[k]>=1000),
                     key=lambda k: (-majors[k]/counts[k],-counts[k],k))[:10]
        assert top == [k for k,n,b in expected if k and n>=1000][:10]
        print(key, top)
        for floor in (1000,10000,50000):
            assert {k for k,n,b in expected if n>=floor and 25*b>=n} == {
                k for k,n in counts.items() if n>=floor and 25*majors[k]>=n}
    actual = sql("""select count(*),count(*) filter(where arrival_eligible),
        count(*) filter(where arrival_eligible and delay_arr>=900)
        from fct_observations join dim_relation using(relation_key)
        where relation='EURST' and relation_direction=%s and month_key=202501""",(direction,)).fetchone()
    assert list(actual) == pool([r[2],r[3],r[5]] for r in ops["days"]
                                if r[0].startswith("2025-01") and r[1]==1)
    print(direction,actual)
    night = sql("""select count(*),count(*) filter(where delay_arr>=900)
        from fct_observations where arrival_eligible and month_key between 202501 and 202512
        and extract(dow from service_date)=1 and arrival_planned_hour=0""").fetchone()
    assert list(night)==pool(r[4:] for r in ops["slots"] if r[2:4]==[1,0])
    print("Monday midnight",night)
    assert not sql("""select exists(select from fct_observations join dim_point using(point_key)
        join dim_relation using(relation_key) where ptcarid='1670' and relation='EURST'
        and month_key between 202501 and 202512)""").fetchone()[0]


if __name__ == "__main__":
    with reader() as conn:
        check(conn)
