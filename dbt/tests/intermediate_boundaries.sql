-- Synthetic cases for both sides, including overnight, negative and missing clocks.
with cases(seconds, expected) as (
    values (-1,'early'),(0,'exact'),(1,'slight'),(359,'slight'),
           (360,'significant'),(899,'significant'),(900,'major'),(null,'missing')
), events(planned, actual, expected) as (
    values (timestamp '2025-01-31 23:59:50', timestamp '2025-02-01 00:00:10',20),
           (timestamp '2025-02-01 00:00:10', timestamp '2025-01-31 23:59:50',-20),
           (null, timestamp '2025-01-01 01:00:00',null),
           (timestamp '2025-01-01 01:00:00',null,null)
)
select 'band' from cases where {{ delay_band('seconds') }} is distinct from expected
union all
select 'elapsed' from events where {{ elapsed_seconds('actual','planned') }} is distinct from expected
