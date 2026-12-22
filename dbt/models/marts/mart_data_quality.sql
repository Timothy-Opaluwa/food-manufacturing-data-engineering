with quality_checks as (

    select
        'beverage_bottling' as dataset_name,
        'Production volume mismatch' as check_name,
        'Daily operation records' as record_grain,

        count(*) as total_records,
        countif(volume_mismatch) as affected_records

    from {{ ref('fact_beverage_daily_operations') }}

    union all

    select
        'beverage_bottling',
        'Daily time balance mismatch',
        'Daily operation records',

        count(*),
        countif(time_balance_mismatch)

    from {{ ref('fact_beverage_daily_operations') }}

    union all

    select
        'beverage_bottling',
        'Hourly time balance mismatch',
        'Hourly operation records',

        count(*),
        countif(time_balance_mismatch)

    from {{ ref('fact_beverage_hourly_operations') }}

    union all

    select
        'beverage_bottling',
        'Rows sharing hourly operation keys',
        'Hourly operation records',

        count(*),
        countif(has_shared_hour_key)

    from {{ ref('fact_beverage_hourly_operations') }}

    union all

    select
        'beverage_bottling',
        'Production periods without operations',
        'Hourly production periods',

        countif(has_production_record),

        countif(
            has_production_record
            and not has_operation_record
        )

    from {{ ref('int_beverage_hourly_alignment') }}

    union all

    select
        'beverage_bottling',
        'Operation periods without production',
        'Distinct hourly operation periods',

        countif(has_operation_record),

        countif(
            has_operation_record
            and not has_production_record
        )

    from {{ ref('int_beverage_hourly_alignment') }}

    union all

    select
        'beverage_bottling',
        'Downtime outside production date range',
        'Downtime events',

        count(*),
        countif(outside_production_date_range)

    from {{ ref('fact_beverage_downtime') }}

    union all

    select
        'yeast_cultivation',
        'Missing original gravity',
        'Offline laboratory records',

        count(*),
        countif(original_gravity_sg is null)

    from {{ ref('fact_yeast_offline_measurements') }}

    union all

    select
        'yeast_cultivation',
        'Missing fermentation degree',
        'Offline laboratory records',

        count(*),
        countif(fermentation_degree_pct is null)

    from {{ ref('fact_yeast_offline_measurements') }}

    union all

    select
        'microbial_kinetics',
        'HPP rows sharing sample keys',
        'HPP experimental measurements',

        count(*),
        countif(has_shared_sample_key)

    from {{ ref('fact_microbial_hpp_measurements') }}

    union all

    select
        'microbial_kinetics',
        'PEF rows sharing sample keys',
        'PEF experimental measurements',

        count(*),
        countif(has_shared_sample_key)

    from {{ ref('fact_microbial_pef_measurements') }}

    union all

    select
        'microbial_kinetics',
        'HPP summaries without matching samples',
        'HPP experimental summaries',

        count(*),
        countif(not has_matching_sample)

    from {{ ref('fact_microbial_hpp_summary') }}

    union all

    select
        'product_quality',
        'Treatment label conflicts',
        'Quality measurements',

        count(*),
        countif(treatment_label_conflict)

    from {{ ref('fact_product_quality') }}

    union all

    select
        'product_quality',
        'Observations with treatment label conflicts',
        'Source observations',

        count(distinct observation_id),

        count(
            distinct if(
                treatment_label_conflict,
                observation_id,
                null
            )
        )

    from {{ ref('fact_product_quality') }}

    union all

    select
        'product_quality',
        'Storage day mismatch',
        'Quality measurements',

        count(*),
        countif(storage_day_mismatch)

    from {{ ref('fact_product_quality') }}

    union all

    select
        'product_quality',
        'Missing measurement values',
        'Quality measurements',

        count(*),
        countif(measurement_value is null)

    from {{ ref('fact_product_quality') }}

)

select
    dataset_name,
    check_name,
    record_grain,

    total_records,
    affected_records,

    total_records - affected_records
        as unaffected_records,

    safe_divide(
        affected_records,
        total_records
    ) * 100 as issue_rate_pct,

    case
        when total_records = 0 then 'NO DATA'
        when affected_records = 0 then 'PASSED'
        else 'REVIEW REQUIRED'
    end as quality_status

from quality_checks
