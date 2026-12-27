{{ config(materialized='view', schema='intermediate') }}

-- One selected snapshot only. Keep the historical name alongside later labels.
select
    e.*,
    e.service_date = date '2025-01-13' as is_jan13_alternative_service_day,
    p.ptcarid is not null as point_matched,
    p.batch_id as point_batch_id,
    p.part as point_part,
    p.row_no as point_row_no,
    p.snapshot_date as point_snapshot_date,
    p.ptcarid, p.taftapcode, p.symbolicname,
    p.shortnamefrench, p.shortnamedutch, p.longnamefrench, p.longnamedutch,
    p.commercialshortnamefrench, p.commercialshortnamedutch,
    p.commercialmiddlenamefrench, p.commercialmiddlenamedutch,
    p.commerciallongnamefrench, p.commerciallongnamedutch,
    p.classification, p.class_en, p.class_fr, p.latitude, p.longitude, p.geo_shape
from {{ ref('int_call_events') }} e
left join {{ ref('stg_operational_points') }} p on e.ptcar_no = p.ptcarid
