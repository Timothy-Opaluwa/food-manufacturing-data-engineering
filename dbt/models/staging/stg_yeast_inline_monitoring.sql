select *
from {{ source('food_silver', 'yeast_inline_monitoring') }}
