select
    'HPP' as processing_method,
    sample_code,
    treatment_description,

    log_reduction,
    standard_deviation,
    has_matching_sample,

    source_file,
    source_sheet,
    source_row_number

from {{ ref('stg_microbial_hpp_summary') }}
