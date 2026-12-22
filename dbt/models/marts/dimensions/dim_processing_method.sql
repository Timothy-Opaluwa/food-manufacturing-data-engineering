with methods as (

    select distinct
        processing_method_from_code as processing_method

    from {{ ref('stg_product_quality_measurements') }}

)

select
    processing_method,

    case processing_method
        when 'HPP' then 'High Pressure Processing'
        when 'PEF' then 'Pulsed Electric Field'
        when 'Ohmic' then 'Ohmic Heating'
        when 'Thermal' then 'Thermal Treatment'
    end as processing_method_name

from methods
