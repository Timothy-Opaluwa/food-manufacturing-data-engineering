with source_dates as (

    select date as operation_date
    from {{ ref('stg_beverage_hourly_production') }}

    union all

    select date
    from {{ ref('stg_beverage_daily_operations') }}

    union all

    select date
    from {{ ref('stg_beverage_hourly_operations') }}

    union all

    select date
    from {{ ref('stg_beverage_downtime_events') }}

),

date_bounds as (

    select
        min(operation_date) as start_date,
        max(operation_date) as end_date
    from source_dates

),

calendar as (

    select date_day
    from date_bounds,
    unnest(
        generate_date_array(start_date, end_date)
    ) as date_day

)

select
    date_day,
    extract(year from date_day) as calendar_year,
    extract(quarter from date_day) as calendar_quarter,
    extract(month from date_day) as calendar_month,
    format_date('%B', date_day) as month_name,
    extract(isoyear from date_day) as iso_year,
    extract(isoweek from date_day) as iso_week,
    extract(day from date_day) as day_of_month,
    format_date('%A', date_day) as day_name,
    extract(dayofweek from date_day) in (1, 7) as is_weekend

from calendar
