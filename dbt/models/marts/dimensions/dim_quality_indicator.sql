select distinct
    measurement_id,
    measurement_name,
    quality_category,
    measurement_unit,
    source_file,
    source_sheet,
    source_column_number,

    case
        when measurement_unit is null then 'Not stated in workbook header'
        else 'Documented in workbook'
    end as unit_documentation_status

from {{ ref('stg_product_quality_measurements') }}
