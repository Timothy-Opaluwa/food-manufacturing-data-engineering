select
    date as date_day,
    hour_start,
    hour_end,

    monitored_time_h,
    operation_time_h,
    downtime_h,

    efficiency as source_efficiency_ratio,

    efficiency * 100
        as reported_efficiency_pct,

    safe_divide(
        operation_time_h,
        monitored_time_h
    ) * 100 as calculated_efficiency_pct,

    has_shared_hour_key,
    has_matching_production,
    time_balance_difference_h,
    time_balance_mismatch,

    source_file,
    source_sheet,
    source_row_number

from {{ ref('stg_beverage_hourly_operations') }}
