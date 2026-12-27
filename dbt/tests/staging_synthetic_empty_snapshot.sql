-- A different active snapshot must never satisfy the requested selection.
with other_release as (
    select '00000000-0000-0000-0000-000000000000'::uuid as batch_id,
           '{"ptcarid":"007"}'::jsonb as payload
),
violations as ({{ point_violations('other_release') }})
select 'missing snapshot did not raise a violation' as problem
where not exists (select from violations where selected_rows=0)
