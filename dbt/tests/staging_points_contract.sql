select p.batch_id, p.row_no
from {{ ref('stg_operational_points') }} p
left join {{ source('infrabel','active_operational_points') }} r using(batch_id,part,row_no)
where p.batch_id <> {{ selected_points_id() }}
   or p.snapshot_date <> date '{{ var("operational_points_snapshot") }}'
   or r.batch_id is null or p.ptcarid is distinct from r.payload->>'ptcarid'
   or not (r.payload ?& array['ptcarid','taftapcode','symbolicname','shortnamefrench','shortnamedutch','longnamefrench','longnamedutch','commercialshortnamefrench','commercialshortnamedutch','commercialmiddlenamefrench','commercialmiddlenamedutch','commerciallongnamefrench','commerciallongnamedutch','classification','class_en','class_fr','geo_shape','geo_point_2d'])
   or p.latitude not between -90 and 90 or p.longitude not between -180 and 180
   or (p.latitude is null) <> (p.longitude is null)
