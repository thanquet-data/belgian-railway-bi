-- Read only. Bind the February historical candidate, independent of active views.
with calls as (
    select nullif(delay_arr,'')::int as arr, nullif(delay_dep,'')::int as dep,
        datdep,real_date_arr,real_date_dep,planned_date_arr,planned_date_dep,
        not ('' in (planned_date_arr,real_date_arr,planned_time_arr,real_time_arr,delay_arr)) as a,
        not ('' in (planned_date_dep,real_date_dep,planned_time_dep,real_time_dep,delay_dep)) as d
    from raw.historical_calls where batch_id=%s
)
select count(*) as observations,count(distinct datdep) as days,
    count(*) filter(where a) eligible_arr,
    count(*) filter(where a and arr<360) under_arr,
    count(*) filter(where a and arr>=900) major_arr,
    count(*) filter(where d) eligible_dep,
    count(*) filter(where d and dep<360) under_dep,
    count(*) filter(where d and dep>=900) major_dep,
    count(*) filter(where a and arr>0) as positive_arr,
    sum(arr) filter(where a and arr>0) as positive_seconds,
    count(*) filter(where '01MAR2025' in (real_date_arr,real_date_dep)) march_actual,
    count(*) filter(where '01MAR2025' in (planned_date_arr,planned_date_dep)) march_planned,
    count(*) filter(where nullif(real_date_arr,'')<>datdep or nullif(real_date_dep,'')<>datdep) different_day,
    count(*) filter(where to_date(nullif(real_date_arr,''),'DDMONYYYY')>to_date(datdep,'DDMONYYYY')
        or to_date(nullif(real_date_dep,''),'DDMONYYYY')>to_date(datdep,'DDMONYYYY')) later_day,
    count(*) filter(where left(datdep,2)::int>=22) last_week
from calls;
