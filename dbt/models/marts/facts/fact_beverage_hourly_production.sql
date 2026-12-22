select
    date as date_day,
    hour_start,
    hour_end,
    production_gallons,
    has_matching_operation,

    source_file,
    source_sheet,
    source_row_number

from {{ ref('stg_beverage_hourly_production') }}
