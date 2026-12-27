select coalesce(f.reporting_month,s.reporting_month) as issue
from {{ ref('stg_national_monthly') }} s
full join {{ ref('fct_national_monthly') }} f using (batch_id,part,row_no)
left join {{ ref('dim_month') }} m on m.month_key=f.month_key
where m.month_start is null or m.month_start is distinct from s.reporting_month
   or to_jsonb(s) is distinct from (to_jsonb(f) - 'month_key')
