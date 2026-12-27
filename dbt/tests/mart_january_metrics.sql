{{ config(tags=['baseline_2025_01']) }}
select 'observations' as issue from {{ ref('fct_observations') }}
where month_key=202501
having count(*)<>1965004 or count(distinct point_key)<>628 or count(point_key)<>1965004
    or count(*) filter(where arrival_eligible)<>1869060
    or count(*) filter(where arrival_under_six_minutes)<>1712336
    or count(*) filter(where arrival_major)<>42052
    or count(*) filter(where arrival_eligible and delay_arr>0)<>1350016
    or sum(delay_arr) filter(where arrival_eligible and delay_arr>0)<>242779080
    or count(*) filter(where departure_eligible)<>1869225
    or count(*) filter(where departure_under_six_minutes)<>1715756
    or count(*) filter(where departure_major)<>41040
    or count(*) filter(where not arrival_agrees)<>414179
    or count(*) filter(where not departure_agrees)<>145060
    or count(*) filter(where arrival_incomplete)<>4
    or count(*) filter(where departure_incomplete)<>6
    or count(*) filter(where arrival_gap_seconds=50)<>103963
    or count(*) filter(where real_date_arr=date '2025-02-01' or real_date_dep=date '2025-02-01')<>355
union all
select 'national' from {{ ref('fct_national_monthly') }} where month_key=202501
-- The baseline was displayed at two decimals. Preserve the full published value.
having count(*)<>1 or count(*) filter(where reg=105054 and tel=115021
    and round(regelmaat,2)=91.33 and round(100.0*reg/nullif(tel,0),2)=round(regelmaat,2)
    and reg_neutr=107705 and round(regelmaatneutralisatie,2)=93.64)<>1
