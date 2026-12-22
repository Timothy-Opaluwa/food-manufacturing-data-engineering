select
    date as date_day,
    product_type_l,
    production_units,
    liters_produced,
    production_start_time,
    production_end_time,

    efficiency as source_efficiency_ratio,

    efficiency * 100
        as reported_efficiency_pct,

    safe_divide(
        operation_time_dec,
        monitored_time_dec
    ) * 100 as calculated_efficiency_pct,

    gallons_per_hour as source_gallons_per_hour,

    monitored_time_dec as monitored_time_h,
    operation_time_dec as operation_time_h,
    pause_time_dec as pause_time_h,

    expected_liters,
    volume_mismatch,
    time_balance_difference_h,
    time_balance_mismatch,

    source_file,
    source_sheet,
    source_row_number

from {{ ref('stg_beverage_daily_operations') }}
