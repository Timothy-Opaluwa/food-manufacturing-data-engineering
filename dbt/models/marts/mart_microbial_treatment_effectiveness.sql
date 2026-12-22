with hpp_conditions as (

    select
        sample_code,
        juice_type,
        pressure_mpa,
        treatment_duration_min,

        count(*) as replicate_count,

        avg(log_count) as mean_log_count

    from {{ ref('fact_microbial_hpp_measurements') }}

    where not is_untreated_control

    group by
        sample_code,
        juice_type,
        pressure_mpa,
        treatment_duration_min

),

hpp_effectiveness as (

    select
        'HPP' as processing_method,

        c.juice_type,
        s.sample_code,
        s.treatment_description,

        c.pressure_mpa,
        c.treatment_duration_min,

        cast(null as float64)
            as electric_field_kv_per_cm,

        cast(null as float64)
            as specific_energy_kj_per_l,

        c.replicate_count,
        c.mean_log_count,

        s.log_reduction as mean_log_reduction,

        s.standard_deviation
            as log_reduction_stddev,

        'Published HPP experimental summary'
            as calculation_basis

    from {{ ref('fact_microbial_hpp_summary') }} as s

    inner join hpp_conditions as c
        on s.sample_code = c.sample_code

),

pef_effectiveness as (

    select
        'PEF' as processing_method,

        juice_type,
        sample_code,

        treatment as treatment_description,

        cast(null as float64)
            as pressure_mpa,

        cast(null as float64)
            as treatment_duration_min,

        electric_field_kv_per_cm,
        specific_energy_kj_per_l,

        count(*) as replicate_count,

        avg(log_count) as mean_log_count,

        avg(log_reduction)
            as mean_log_reduction,

        stddev_samp(log_reduction)
            as log_reduction_stddev,

        'Calculated from source replicate log reductions'
            as calculation_basis

    from {{ ref('fact_microbial_pef_measurements') }}

    where not is_untreated_control

    group by
        juice_type,
        sample_code,
        treatment,
        electric_field_kv_per_cm,
        specific_energy_kj_per_l

),

combined as (

    select *
    from hpp_effectiveness

    union all

    select *
    from pef_effectiveness

)

select
    c.processing_method,
    d.processing_method_name,

    c.juice_type,
    c.sample_code,
    c.treatment_description,

    c.pressure_mpa,
    c.treatment_duration_min,

    c.electric_field_kv_per_cm,
    c.specific_energy_kj_per_l,

    c.replicate_count,
    c.mean_log_count,
    c.mean_log_reduction,
    c.log_reduction_stddev,

    c.calculation_basis

from combined as c

left join {{ ref('dim_processing_method') }} as d
    on c.processing_method = d.processing_method
