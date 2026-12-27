{{ config(severity='warn') }}
select observation_key, ptcar_no
from {{ ref('int_call_context') }}
where not point_matched
