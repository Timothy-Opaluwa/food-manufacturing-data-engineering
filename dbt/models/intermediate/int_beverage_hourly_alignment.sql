with production as (

    select
        date_day,
        hour_start,
        hour_end,
        production_gallons

    from {{ ref('fact_beverage_hourly_production') }}

),

operations as (

    select
        date_day,
        hour_start,
        hour_end,

        count(*) as operation_record_count,

        if(
            count(*) = 1,
            max(monitored_time_h),
            null
        ) as monitored_time_h,

        if(
            count(*) = 1,
            max(operation_time_h),
            null
        ) as operation_time_h,

        if(
            count(*) = 1,
            max(downtime_h),
            null
        ) as downtime_h,

        if(
            count(*) = 1,
            max(calculated_efficiency_pct),
            null
        ) as calculated_efficiency_pct

    from {{ ref('fact_beverage_hourly_operations') }}

    group by
        date_day,
        hour_start,
        hour_end

)

select
    coalesce(p.date_day, o.date_day) as date_day,
    coalesce(p.hour_start, o.hour_start) as hour_start,
    coalesce(p.hour_end, o.hour_end) as hour_end,

    p.production_gallons,

    o.monitored_time_h,
    o.operation_time_h,
    o.downtime_h,
    o.calculated_efficiency_pct,

    coalesce(o.operation_record_count, 0)
        as operation_record_count,

    p.date_day is not null
        as has_production_record,

    o.date_day is not null
        as has_operation_record,

    coalesce(o.operation_record_count, 0) > 1
        as ambiguous_operation_hour

from production as p

full outer join operations as o

    on p.date_day = o.date_day
    and p.hour_start = o.hour_start
    and p.hour_end = o.hour_end
