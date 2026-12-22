select *
from {{ source('food_silver', 'product_quality_measurements') }}
