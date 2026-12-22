select *
from {{ source('food_silver', 'beverage_daily_operations') }}
