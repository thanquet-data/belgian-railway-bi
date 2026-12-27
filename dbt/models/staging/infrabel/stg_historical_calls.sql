{{ config(materialized='view') }}

with typed as (
    select
        batch_id, part, row_no,
        batch_id::text || ':' || part::text || ':' || row_no::text as observation_key,
        train_no, train_serv, relation, relation_direction, ptcar_no, ptcar_lg_nm_nl,
        thop1_cod, circ_typ, line_no_arr, line_no_dep,
        {{ railway_date('datdep') }} as service_date,
        {% for event in ['planned_date_arr','planned_date_dep','real_date_arr','real_date_dep'] %}
        {{ railway_date(event) }} as {{ event }},
        {% endfor %}
        {% for clock in ['planned_time_arr','planned_time_dep','real_time_arr','real_time_dep'] %}
        {{ railway_clock(clock) }} as {{ clock }},
        {% endfor %}
        {{ railway_seconds('delay_arr') }} as delay_arr,
        {{ railway_seconds('delay_dep') }} as delay_dep
    from {{ source('infrabel', 'active_historical_calls') }}
)
select typed.*,
    planned_date_arr + planned_time_arr as planned_arrival_at,
    planned_date_dep + planned_time_dep as planned_departure_at,
    real_date_arr + real_time_arr as actual_arrival_at,
    real_date_dep + real_time_dep as actual_departure_at
from typed
