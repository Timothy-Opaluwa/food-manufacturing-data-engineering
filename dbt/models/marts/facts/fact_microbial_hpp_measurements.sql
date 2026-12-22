select
    'HPP' as processing_method,
    juice_type,
    treatment,
    sample_code,
    replicate,

    treatment = 'untreated'
        as is_untreated_control,

    pressure_mpa,
    treatment_duration_min,
    log_count,

    has_shared_sample_key,

    source_file,
    source_sheet,
    source_row_number

from {{ ref('stg_microbial_hpp_measurements') }}
