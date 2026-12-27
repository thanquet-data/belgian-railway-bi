{% test valid_provenance(model) %}
    select batch_id, part, row_no
    from {{ model }}
    group by batch_id, part, row_no
    having count(*) <> 1 or part < 1 or row_no < 1
{% endtest %}

{% macro selected_points_id() %}
    {# Independent approval pair from M3-G. Reject overrides before compiling SQL. #}
    {% if var('operational_points_snapshot') != '2026-12-26'
          or var('operational_points_batch_id') != '1612053e-27f8-4aba-8331-be7d8001dd8c' %}
        {{ exceptions.raise_compiler_error('Unapproved point batch or capture date. Check the M3-G release record.') }}
    {% endif %}
    '{{ var("operational_points_batch_id") }}'::uuid
{% endmacro %}

{% macro point_violations(relation) %}
    select count(*) as selected_rows
    from {{ relation }}
    where batch_id = {{ selected_points_id() }}
    having count(*) = 0
        or count(*) <> count(distinct nullif(trim(payload->>'ptcarid'), ''))
        or bool_or(jsonb_typeof(payload->'ptcarid') is distinct from 'string')
{% endmacro %}

{% macro check_point_release() %}
do $guard$
begin
    if exists ({{ point_violations(source('infrabel', 'active_operational_points')) }}) then
        raise exception 'Approved point snapshot missing, empty or incompatible';
    end if;
end
$guard$
{% endmacro %}
