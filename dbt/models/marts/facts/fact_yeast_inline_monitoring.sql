select
    experiment_id,
    elapsed_time_h,

    dissolved_co2_pct_sat,
    dissolved_o2_pct_air_sat,
    temperature_c,
    ph,
    agitation_rate_rpm,

    transmission_au,
    reflection_au,
    conductivity_ms_per_cm,
    permittivity_pf_per_cm,

    fc_khz,
    delta_eps_pf_per_cm,
    alpha,
    cole_fit_r2,
    cole_fit_rmse,

    c_300_khz,
    c_374_khz,
    c_466_khz,
    c_580_khz,
    c_720_khz,
    c_896_khz,
    c_1118_khz,
    c_1392_khz,
    c_1729_khz,
    c_2155_khz,
    c_2689_khz,
    c_3347_khz,
    c_4158_khz,
    c_5188_khz,
    c_6447_khz,
    c_8030_khz,
    c_9995_khz,

    antifoam_indicator,
    antifoam_volume_ml,

    source_file,
    source_row_number

from {{ ref('stg_yeast_inline_monitoring') }}
