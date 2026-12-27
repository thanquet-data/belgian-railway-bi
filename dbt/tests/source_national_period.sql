select payload->>'maand' as period
from {{ source('infrabel','active_national_monthly') }}
group by 1
having count(*) <> 1
   or bool_or(coalesce(payload->>'maand','') !~ '^[0-9]{4}-(0[1-9]|1[0-2])$'
       or payload->>'jaar' is distinct from left(payload->>'maand',4))
