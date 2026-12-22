select
    experiment_id,
    elapsed_time_h,

    vcd_mean_cells_per_ml,
    vcd_sem_cells_per_ml,

    tcd_mean_cells_per_ml,
    tcd_sem_cells_per_ml,

    viability_mean_pct,
    viability_sem_pct,

    safe_divide(
        vcd_mean_cells_per_ml,
        tcd_mean_cells_per_ml
    ) * 100 as viable_to_total_mean_ratio_pct,

    avg_diameter_mean_um,
    avg_diameter_sem_um,

    density_g_per_cm3,
    refractive_index,
    original_gravity_sg,
    real_extract_sg,
    residual_extract_sg,

    alcohol_content_pct_ww,
    fermentation_degree_pct,
    energy_kcal_per_100_ml,
    osmolality_mosm_per_kg,

    source_file,
    source_row_number

from {{ ref('stg_yeast_offline_measurements') }}
