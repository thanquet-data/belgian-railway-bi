select n.batch_id, n.row_no
from {{ ref('stg_national_monthly') }} n
join {{ source('infrabel','active_national_monthly') }} r using (batch_id,part,row_no)
where not (r.payload ?& array['jaar','maand','regelmaat','tel','reg','min_rt',
    'regelmaatneutralisatie','reg_neutr','tel_ytd','reg_ytd','regelmaat_ytd'])
   or n.reporting_year <> extract(year from n.reporting_month)
   or extract(day from n.reporting_month) <> 1
   or to_char(n.reporting_month,'YYYY-MM') <> r.payload->>'maand'
   or n.tel <= 0 or n.reg not between 0 and n.tel
   or n.regelmaat not between 0 and 100
   or round(n.regelmaat,2) <> round(100.0*n.reg/nullif(n.tel,0),2)
   or n.regelmaatneutralisatie not between 0 and 100
   or n.reg_neutr not between 0 and n.tel
   or n.reg_ytd not between 0 and n.tel_ytd
   or n.regelmaat_ytd not between 0 and 100
