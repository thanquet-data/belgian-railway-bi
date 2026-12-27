{{ config(tags=['baseline_2025_02']) }}
-- February service includes some March events. Keep future releases out of these counts.
select 'calls' as problem from {{ ref('fct_observations') }} where month_key=202502
having count(*)<>1522221 or count(distinct service_date)<>28
    or count(*) filter(where batch_id='108836c8-fef8-4abb-9e40-407b9069da21')<>1522221
    or count(distinct point_key)<>629 or count(point_key)<>1522221
    or count(*) filter(where arrival_eligible)<>1444750
    or count(*) filter(where arrival_under_six_minutes)<>1295654
    or count(*) filter(where arrival_major)<>42370
    or count(*) filter(where departure_eligible)<>1444872
    or count(*) filter(where departure_under_six_minutes)<>1298469
    or count(*) filter(where departure_major)<>41499
    or count(*) filter(where not arrival_agrees)<>309221
    or count(*) filter(where not departure_agrees)<>111222
    or count(*) filter(where arrival_incomplete)<>5
    or count(*) filter(where departure_incomplete)<>6
    or count(*) filter(where date '2025-03-01' in (real_date_arr,real_date_dep))<>46
union all
select 'national' from {{ ref('fct_national_monthly') }} where month_key in (202501,202502)
having count(*)<>2 or sum(tel)<>204496 or sum(reg)<>185243
    or count(*) filter(where month_key=202502 and batch_id='86119f3d-0bee-4e29-bbd7-bcd8c3d80880'
       and reg=80189 and tel=89475 and reg_neutr=83214 and reg_ytd=185243 and tel_ytd=204496
       and round(regelmaat_ytd,2)=90.59)<>1
