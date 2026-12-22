select
    f.date_day,
    d.calendar_year,
    d.calendar_month,
    d.month_name,
    d.iso_week,
    d.day_name,
    d.is_weekend,

    f.product_type_l,
    f.production_units,
    f.liters_produced,

    f.monitored_time_h,
    f.operation_time_h,
    f.pause_time_h,

    f.reported_efficiency_pct,
    f.calculated_efficiency_pct,

    f.reported_efficiency_pct
        - f.calculated_efficiency_pct
        as efficiency_difference_pct_points,

    safe_divide(
        f.liters_produced,
        f.operation_time_h
    ) as liters_per_operating_hour,

    safe_divide(
        f.liters_produced,
        f.monitored_time_h
    ) as liters_per_monitored_hour,

    f.volume_mismatch,
    f.time_balance_mismatch,
    f.time_balance_difference_h

from {{ ref('fact_beverage_daily_operations') }} as f

left join {{ ref('dim_date') }} as d
    on f.date_day = d.date_day
