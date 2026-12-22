with duplicate_keys as (

    select
        'mart_yeast_process_monitoring' as model_name,
        count(*) as duplicate_count

    from {{ ref('mart_yeast_process_monitoring') }}

    group by
        experiment_id,
        elapsed_hour

    having count(*) > 1

    union all

    select
        'mart_product_quality_retention',
        count(*)

    from {{ ref('mart_product_quality_retention') }}

    group by
        processing_method,
        measurement_id,
        sample_stage,
        storage_days

    having count(*) > 1

    union all

    select
        'int_beverage_hourly_alignment',
        count(*)

    from {{ ref('int_beverage_hourly_alignment') }}

    group by
        date_day,
        hour_start,
        hour_end

    having count(*) > 1

    union all

    select
        'mart_data_quality',
        count(*)

    from {{ ref('mart_data_quality') }}

    group by
        dataset_name,
        check_name

    having count(*) > 1

)

select *
from duplicate_keys
