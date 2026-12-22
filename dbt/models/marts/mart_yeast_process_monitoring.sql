with hourly_monitoring as (

    select
        experiment_id,

        cast(floor(elapsed_time_h) as int64)
            as elapsed_hour,

        count(*) as sensor_record_count,

        min(elapsed_time_h) as first_observation_h,
        max(elapsed_time_h) as last_observation_h,

        avg(temperature_c) as avg_temperature_c,
        min(temperature_c) as min_temperature_c,
        max(temperature_c) as max_temperature_c,

        avg(ph) as avg_ph,
        min(ph) as min_ph,
        max(ph) as max_ph,

        avg(dissolved_o2_pct_air_sat)
            as avg_dissolved_o2_pct,

        min(dissolved_o2_pct_air_sat)
            as min_dissolved_o2_pct,

        max(dissolved_o2_pct_air_sat)
            as max_dissolved_o2_pct,

        avg(dissolved_co2_pct_sat)
            as avg_dissolved_co2_pct,

        avg(agitation_rate_rpm)
            as avg_agitation_rate_rpm,

        avg(conductivity_ms_per_cm)
            as avg_conductivity_ms_per_cm,

        avg(permittivity_pf_per_cm)
            as avg_permittivity_pf_per_cm

    from {{ ref('fact_yeast_inline_monitoring') }}

    group by
        experiment_id,
        elapsed_hour

)

select
    h.experiment_id,
    e.cultivation_scale,

    h.elapsed_hour,
    h.sensor_record_count,

    h.first_observation_h,
    h.last_observation_h,

    h.avg_temperature_c,
    h.min_temperature_c,
    h.max_temperature_c,

    h.avg_ph,
    h.min_ph,
    h.max_ph,

    h.avg_dissolved_o2_pct,
    h.min_dissolved_o2_pct,
    h.max_dissolved_o2_pct,

    h.avg_dissolved_co2_pct,
    h.avg_agitation_rate_rpm,
    h.avg_conductivity_ms_per_cm,
    h.avg_permittivity_pf_per_cm

from hourly_monitoring as h

left join {{ ref('dim_yeast_experiment') }} as e
    on h.experiment_id = e.experiment_id
