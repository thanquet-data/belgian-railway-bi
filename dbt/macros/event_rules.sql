{% macro delay_band(seconds) -%}
case
    when {{ seconds }} is null then 'missing'
    when {{ seconds }} < 0 then 'early'
    when {{ seconds }} = 0 then 'exact'
    when {{ seconds }} < 360 then 'slight'
    when {{ seconds }} < 900 then 'significant'
    else 'major'
end
{%- endmacro %}

{% macro elapsed_seconds(actual, planned) -%}
extract(epoch from ({{ actual }} - {{ planned }}))::bigint
{%- endmacro %}
