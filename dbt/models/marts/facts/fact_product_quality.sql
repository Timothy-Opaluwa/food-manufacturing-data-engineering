select
    observation_id,
    measurement_id,

    source_sample_code,
    standardised_sample_code,
    source_treatment,

    processing_method_from_code
        as processing_method,

    sample_stage,
    storage_days,
    storage_days_from_code,

    measurement_value,

    treatment_label_conflict,
    storage_day_mismatch,

    source_file,
    source_sheet,
    source_row_number,
    source_column_number

from {{ ref('stg_product_quality_measurements') }}
