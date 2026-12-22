select
    downtime_id,
    date as date_day,
    downtime_start_time,
    downtime_end_time,
    downtime_time,

    downtime_seconds,

    downtime_seconds / 60.0
        as downtime_minutes,

    downtime_seconds / 3600.0
        as downtime_hours,

    outside_production_date_range,

    source_file,
    source_sheet,
    source_row_number

from {{ ref('stg_beverage_downtime_events') }}
