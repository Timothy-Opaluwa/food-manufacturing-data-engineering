select *
from {{ source('food_silver', 'beverage_hourly_production') }}
