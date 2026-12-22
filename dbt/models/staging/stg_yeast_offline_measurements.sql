select *
from {{ source('food_silver', 'yeast_offline_measurements') }}
