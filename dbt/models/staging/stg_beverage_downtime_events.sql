select *
from {{ source('food_silver', 'beverage_downtime_events') }}
