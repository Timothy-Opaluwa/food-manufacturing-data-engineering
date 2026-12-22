select
    experiment_id,
    cultivation_scale

from {{ ref('stg_yeast_inline_monitoring') }}

union distinct

select
    experiment_id,
    cultivation_scale

from {{ ref('stg_yeast_offline_measurements') }}
