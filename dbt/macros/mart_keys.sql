{% macro month_id(d) -%}
(extract(year from {{ d }})::int * 100 + extract(month from {{ d }})::int)
{%- endmacro %}

{% macro relation_id() -%}
-- Reversible UTF-8 bytes avoid case-insensitive key collisions in BI clients.
encode(convert_to(jsonb_build_array(train_serv, relation, relation_direction)::text, 'UTF8'), 'hex')
{%- endmacro %}

{% macro point_id(batch, id) -%}
{{ batch }}::text || ':' || {{ id }}
{%- endmacro %}
