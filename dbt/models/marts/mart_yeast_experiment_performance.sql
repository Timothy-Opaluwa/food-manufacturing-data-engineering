with inline_summary as (

    select
        experiment_id,
        count(*) as inline_record_count,

        min(elapsed_time_h) as first_inline_time_h,
        max(elapsed_time_h) as last_inline_time_h,

        min(temperature_c) as min_temperature_c,
        avg(temperature_c) as avg_temperature_c,
        max(temperature_c) as max_temperature_c,

        min(ph) as min_ph,
        avg(ph) as avg_ph,
        max(ph) as max_ph,

        min(dissolved_o2_pct_air_sat)
            as min_dissolved_o2_pct,

        avg(dissolved_o2_pct_air_sat)
            as avg_dissolved_o2_pct,

        avg(dissolved_co2_pct_sat)
            as avg_dissolved_co2_pct,

        avg(agitation_rate_rpm)
            as avg_agitation_rate_rpm

    from {{ ref('fact_yeast_inline_monitoring') }}

    group by experiment_id

),

offline_summary as (

    select
        experiment_id,
        count(*) as offline_record_count,

        array_agg(
            struct(
                elapsed_time_h,
                viability_mean_pct,
                vcd_mean_cells_per_ml
            )
            order by elapsed_time_h
            limit 1
        )[offset(0)] as initial_measurement,

        array_agg(
            struct(
                elapsed_time_h,
                viability_mean_pct,
                vcd_mean_cells_per_ml,
                tcd_mean_cells_per_ml,
                alcohol_content_pct_ww,
                fermentation_degree_pct,
                original_gravity_sg,
                residual_extract_sg
            )
            order by elapsed_time_h desc
            limit 1
        )[offset(0)] as final_measurement

    from {{ ref('fact_yeast_offline_measurements') }}

    group by experiment_id

)

select
    e.experiment_id,
    e.cultivation_scale,

    i.inline_record_count,
    o.offline_record_count,

    i.first_inline_time_h,
    i.last_inline_time_h,

    i.last_inline_time_h - i.first_inline_time_h
        as observed_monitoring_duration_h,

    i.min_temperature_c,
    i.avg_temperature_c,
    i.max_temperature_c,

    i.min_ph,
    i.avg_ph,
    i.max_ph,

    i.min_dissolved_o2_pct,
    i.avg_dissolved_o2_pct,
    i.avg_dissolved_co2_pct,
    i.avg_agitation_rate_rpm,

    o.initial_measurement.elapsed_time_h
        as first_offline_time_h,

    o.final_measurement.elapsed_time_h
        as last_offline_time_h,

    o.initial_measurement.viability_mean_pct
        as initial_viability_pct,

    o.final_measurement.viability_mean_pct
        as final_viability_pct,

    o.final_measurement.viability_mean_pct
        - o.initial_measurement.viability_mean_pct
        as viability_change_pct_points,

    o.initial_measurement.vcd_mean_cells_per_ml
        as initial_viable_cells_per_ml,

    o.final_measurement.vcd_mean_cells_per_ml
        as final_viable_cells_per_ml,

    safe_divide(
        o.final_measurement.vcd_mean_cells_per_ml,
        o.initial_measurement.vcd_mean_cells_per_ml
    ) as viable_cell_growth_factor,

    o.final_measurement.tcd_mean_cells_per_ml
        as final_total_cells_per_ml,

    o.final_measurement.alcohol_content_pct_ww
        as final_alcohol_content_pct_ww,

    o.final_measurement.fermentation_degree_pct
        as final_fermentation_degree_pct,

    o.final_measurement.original_gravity_sg
        as final_original_gravity_sg,

    o.final_measurement.residual_extract_sg
        as final_residual_extract_sg

from {{ ref('dim_yeast_experiment') }} as e

left join inline_summary as i
    on e.experiment_id = i.experiment_id

left join offline_summary as o
    on e.experiment_id = o.experiment_id
