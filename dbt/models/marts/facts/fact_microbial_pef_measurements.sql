select
    'PEF' as processing_method,
    juice_type,
    treatment,
    sample_code,
    replicate,

    treatment = 'untreated'
        as is_untreated_control,

    electric_field_kv_per_cm,
    specific_energy_kj_per_l,

    log_dilution,
    dilution_factor,
    diluted_count,
    total_count,

    log_reduction,
    negative_log_reduction,
    log_count,

    has_shared_sample_key,

    source_file,
    source_sheet,
    source_row_number

from {{ ref('stg_microbial_pef_measurements') }}
