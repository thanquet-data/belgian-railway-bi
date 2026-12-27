{# Empty fields become NULL. Invalid nonempty fields must raise a PostgreSQL error. #}
{% macro railway_date(field) -%}
case
  when {{ field }} = '' or {{ field }} is null then null::date
  when {{ field }} ~ '^[0-9]{2}[A-Z]{3}[0-9]{4}$' then
    make_date(right({{ field }},4)::integer,
      coalesce(array_position(array['JAN','FEB','MAR','APR','MAY','JUN',
                                    'JUL','AUG','SEP','OCT','NOV','DEC'],
                              substr({{ field }},3,3)), 0),
      left({{ field }},2)::integer)
  else ('invalid date: ' || {{ field }})::date
end
{%- endmacro %}

{% macro railway_clock(field) -%}
case
  when {{ field }} = '' or {{ field }} is null then null::time
  when {{ field }} ~ '^([0-9]|[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]$'
    then lpad({{ field }},8,'0')::time
  else ('invalid time: ' || {{ field }})::time
end
{%- endmacro %}

{% macro railway_seconds(field) -%}
nullif({{ field }}, '')::integer
{%- endmacro %}
