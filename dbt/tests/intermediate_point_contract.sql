select observation_key
from {{ ref('int_call_context') }}
where point_matched is distinct from (ptcarid is not null)
   or (point_matched and (
       ptcarid is distinct from ptcar_no
       or point_batch_id is distinct from {{ selected_points_id() }}
       or point_snapshot_date is distinct from date '{{ var("operational_points_snapshot") }}'
       or point_part is null or point_row_no is null
   ))
