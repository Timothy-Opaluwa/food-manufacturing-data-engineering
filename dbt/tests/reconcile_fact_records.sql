{% set table_pairs = [

    ('stg_beverage_daily_operations',
     'fact_beverage_daily_operations'),

    ('stg_beverage_hourly_production',
     'fact_beverage_hourly_production'),

    ('stg_beverage_hourly_operations',
     'fact_beverage_hourly_operations'),

    ('stg_beverage_downtime_events',
     'fact_beverage_downtime'),

    ('stg_yeast_inline_monitoring',
     'fact_yeast_inline_monitoring'),

    ('stg_yeast_offline_measurements',
     'fact_yeast_offline_measurements'),

    ('stg_microbial_hpp_measurements',
     'fact_microbial_hpp_measurements'),

    ('stg_microbial_hpp_summary',
     'fact_microbial_hpp_summary'),

    ('stg_microbial_pef_measurements',
     'fact_microbial_pef_measurements'),

    ('stg_product_quality_measurements',
     'fact_product_quality')

] %}

with reconciliation as (

    {% for staging_model, fact_model in table_pairs %}

    select
        '{{ fact_model }}' as model_name,

        (select count(*)
         from {{ ref(staging_model) }}) as source_records,

        (select count(*)
         from {{ ref(fact_model) }}) as fact_records

    {% if not loop.last %}
    union all
    {% endif %}

    {% endfor %}

)

select *
from reconciliation
where source_records != fact_records
