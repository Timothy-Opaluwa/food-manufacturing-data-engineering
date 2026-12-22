with reconciliation as (

    select
        'Yeast experiment inline records' as check_name,

        (select count(*)
         from {{ ref('fact_yeast_inline_monitoring') }})
            as expected_records,

        (select coalesce(sum(inline_record_count), 0)
         from {{ ref('mart_yeast_experiment_performance') }})
            as actual_records

    union all

    select
        'Yeast experiment offline records',

        (select count(*)
         from {{ ref('fact_yeast_offline_measurements') }}),

        (select coalesce(sum(offline_record_count), 0)
         from {{ ref('mart_yeast_experiment_performance') }})

    union all

    select
        'Hourly process monitoring records',

        (select count(*)
         from {{ ref('fact_yeast_inline_monitoring') }}),

        (select coalesce(sum(sensor_record_count), 0)
         from {{ ref('mart_yeast_process_monitoring') }})

    union all

    select
        'Product quality measurements',

        (select count(*)
         from {{ ref('fact_product_quality') }}),

        (select coalesce(sum(measurement_count), 0)
         from {{ ref('mart_product_quality_retention') }})

    union all

    select
        'Beverage daily operations',

        (select count(*)
         from {{ ref('fact_beverage_daily_operations') }}),

        (select count(*)
         from {{ ref('mart_beverage_daily_performance') }})

    union all

    select
        'Beverage downtime events',

        (select count(*)
         from {{ ref('fact_beverage_downtime') }}),

        (select coalesce(sum(downtime_event_count), 0)
         from {{ ref('mart_beverage_downtime') }})

    union all

    select
        'HPP experimental summaries',

        (select count(*)
         from {{ ref('fact_microbial_hpp_summary') }}),

        (select count(*)
         from {{ ref('mart_microbial_treatment_effectiveness') }}
         where processing_method = 'HPP')

    union all

    select
        'PEF treated replicate measurements',

        (select count(*)
         from {{ ref('fact_microbial_pef_measurements') }}
         where not is_untreated_control),

        (select coalesce(sum(replicate_count), 0)
         from {{ ref('mart_microbial_treatment_effectiveness') }}
         where processing_method = 'PEF')

)

select *
from reconciliation
where expected_records != actual_records
