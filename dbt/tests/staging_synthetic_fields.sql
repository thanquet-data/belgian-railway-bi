-- Synthetic cases for the same macros as staging.
with cases(d,t,s,expected_at,expected_seconds) as (
    values ('29FEB2024','6:02:01','-9',timestamp '2024-02-29 06:02:01',-9),
           ('01FEB2025','0:00:01','0',timestamp '2025-02-01 00:00:01',0),
           ('31DEC2025','23:59:59','359',timestamp '2025-12-31 23:59:59',359),
           ('01JAN2025','12:00:00','360',timestamp '2025-01-01 12:00:00',360),
           ('','','',null,null)
)
select d,t,s from cases
where ({{ railway_date('d') }} + {{ railway_clock('t') }}) is distinct from expected_at
   or {{ railway_seconds('s') }} is distinct from expected_seconds
   or (d='' and ({{ railway_date('d') }} is not null or {{ railway_clock('t') }} is not null))
