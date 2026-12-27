{{ config(materialized='view', pre_hook="{{ check_point_release() }}") }}

select
    batch_id, part, row_no,
    date '{{ var("operational_points_snapshot") }}' as snapshot_date,
    payload->>'ptcarid' as ptcarid,
    payload->>'taftapcode' as taftapcode,
    payload->>'symbolicname' as symbolicname,
    payload->>'shortnamefrench' as shortnamefrench,
    payload->>'shortnamedutch' as shortnamedutch,
    payload->>'longnamefrench' as longnamefrench,
    payload->>'longnamedutch' as longnamedutch,
    payload->>'commercialshortnamefrench' as commercialshortnamefrench,
    payload->>'commercialshortnamedutch' as commercialshortnamedutch,
    payload->>'commercialmiddlenamefrench' as commercialmiddlenamefrench,
    payload->>'commercialmiddlenamedutch' as commercialmiddlenamedutch,
    payload->>'commerciallongnamefrench' as commerciallongnamefrench,
    payload->>'commerciallongnamedutch' as commerciallongnamedutch,
    payload->>'classification' as classification,
    payload->>'class_en' as class_en,
    payload->>'class_fr' as class_fr,
    nullif(payload #>> '{geo_point_2d,lat}', '')::numeric as latitude,
    nullif(payload #>> '{geo_point_2d,lon}', '')::numeric as longitude,
    payload->'geo_shape' as geo_shape
from {{ source('infrabel', 'active_operational_points') }}
where batch_id = {{ selected_points_id() }}
