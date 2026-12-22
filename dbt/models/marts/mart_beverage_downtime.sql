select
    f.date_day,
    d.calendar_year,
    d.calendar_month,
    d.month_name,
    d.iso_week,
    d.day_name,

    count(*) as downtime_event_count,

    sum(f.downtime_seconds)
        as recorded_downtime_seconds,

    sum(f.downtime_minutes)
        as recorded_downtime_minutes,

    sum(f.downtime_hours)
        as recorded_downtime_hours,

    avg(f.downtime_minutes)
        as avg_downtime_minutes,

    max(f.downtime_minutes)
        as max_downtime_minutes,

    countif(f.outside_production_date_range)
        as events_outside_production_date_range

from {{ ref('fact_beverage_downtime') }} as f

left join {{ ref('dim_date') }} as d
    on f.date_day = d.date_day

group by
    f.date_day,
    d.calendar_year,
    d.calendar_month,
    d.month_name,
    d.iso_week,
    d.day_name
