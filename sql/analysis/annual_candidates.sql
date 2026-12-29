-- Use UUIDs, never the active views, for the pre-publication cohort.
with calls as (
    select b.period, h.datdep, h.ptcar_no,
           case when h.planned_date_arr<>'' and h.planned_time_arr<>''
                  and h.real_date_arr<>'' and h.real_time_arr<>''
                then nullif(h.delay_arr,'')::int end as a,
           case when h.planned_date_dep<>'' and h.planned_time_dep<>''
                  and h.real_date_dep<>'' and h.real_time_dep<>''
                then nullif(h.delay_dep,'')::int end as d,
           (train_no='' or train_serv='' or ptcar_no='') as invalid,
           (real_date_arr<>'' and real_date_arr<>datdep)
              or (real_date_dep<>'' and real_date_dep<>datdep) as other_day
    from raw.historical_calls h join raw.batch b using(batch_id)
    where h.batch_id=any(%s::uuid[])
)
select period,count(*),count(distinct datdep),count(a),count(*) filter(where a<360),
       count(*) filter(where a>=900),count(d),count(*) filter(where d<360),
       count(*) filter(where d>=900),count(*) filter(where a>0),sum(a) filter(where a>0),
       count(*) filter(where other_day),count(*) filter(where invalid)
from calls group by period order by period;
