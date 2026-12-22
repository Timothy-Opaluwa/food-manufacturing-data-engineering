with quality_summary as (

    select
        processing_method,
        measurement_id,
        sample_stage,
        storage_days,

        count(*) as measurement_count,

        avg(measurement_value)
            as mean_measurement_value,

        stddev_samp(measurement_value)
            as measurement_stddev,

        min(measurement_value)
            as min_measurement_value,

        max(measurement_value)
            as max_measurement_value,

        countif(treatment_label_conflict)
            as treatment_conflict_count,

        countif(storage_day_mismatch)
            as storage_mismatch_count

    from {{ ref('fact_product_quality') }}

    group by
        processing_method,
        measurement_id,
        sample_stage,
        storage_days

),

untreated_baseline as (

    select *
    from quality_summary

    where sample_stage = 'untreated'
        and storage_days = 0

),

treated_baseline as (

    select *
    from quality_summary

    where sample_stage = 'treated'
        and storage_days = 0

),

enriched as (

    select
        q.processing_method,
        p.processing_method_name,

        q.measurement_id,
        d.measurement_name,
        d.quality_category,
        d.measurement_unit,
        d.unit_documentation_status,

        q.sample_stage,
        q.storage_days,

        q.measurement_count,
        q.mean_measurement_value,
        q.measurement_stddev,
        q.min_measurement_value,
        q.max_measurement_value,

        q.treatment_conflict_count,
        q.storage_mismatch_count,

        u.mean_measurement_value
            as untreated_baseline_value,

        t.mean_measurement_value
            as treated_day_zero_value,

        u.measurement_count
            as untreated_baseline_count,

        t.measurement_count
            as treated_day_zero_count,

        q.treatment_conflict_count = 0
            and q.storage_mismatch_count = 0
            and coalesce(u.treatment_conflict_count, 1) = 0
            and coalesce(u.storage_mismatch_count, 1) = 0
            as valid_untreated_comparison,

        q.treatment_conflict_count = 0
            and q.storage_mismatch_count = 0
            and coalesce(t.treatment_conflict_count, 1) = 0
            and coalesce(t.storage_mismatch_count, 1) = 0
            as valid_storage_comparison

    from quality_summary as q

    left join {{ ref('dim_quality_indicator') }} as d
        on q.measurement_id = d.measurement_id

    left join {{ ref('dim_processing_method') }} as p
        on q.processing_method = p.processing_method

    left join untreated_baseline as u
        on q.processing_method = u.processing_method
        and q.measurement_id = u.measurement_id

    left join treated_baseline as t
        on q.processing_method = t.processing_method
        and q.measurement_id = t.measurement_id

)

select
    *,

    case
        when sample_stage = 'treated'
            and valid_untreated_comparison

        then mean_measurement_value
            - untreated_baseline_value
    end as change_from_untreated,

    case
        when sample_stage = 'treated'
            and valid_storage_comparison

        then mean_measurement_value
            - treated_day_zero_value
    end as change_from_treated_day_zero,

    case
        when sample_stage = 'treated'
            and valid_untreated_comparison
            and lower(quality_category) in (
                'anthocyanins',
                'polyphenols',
                'vitamins'
            )
            and nullif(trim(measurement_unit), '') is not null
            and untreated_baseline_value > 0
            and min_measurement_value >= 0

        then safe_divide(
            mean_measurement_value,
            untreated_baseline_value
        ) * 100

    end as retention_vs_untreated_pct,

    case
        when sample_stage = 'treated'
            and valid_storage_comparison
            and lower(quality_category) in (
                'anthocyanins',
                'polyphenols',
                'vitamins'
            )
            and nullif(trim(measurement_unit), '') is not null
            and treated_day_zero_value > 0
            and min_measurement_value >= 0

        then safe_divide(
            mean_measurement_value,
            treated_day_zero_value
        ) * 100

    end as storage_retention_pct

from enriched
