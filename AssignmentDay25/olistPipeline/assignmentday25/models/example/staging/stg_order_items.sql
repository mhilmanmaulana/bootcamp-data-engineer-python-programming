select
    trim(order_id) as order_id,
    nullif(trim(order_item_id), '')::integer as order_item_id,
    trim(product_id) as product_id,
    trim(seller_id) as seller_id,
    nullif(trim(shipping_limit_date), '')::timestamp as shipping_limit_date,
    nullif(trim(price), '')::numeric(12, 2) as price,
    nullif(trim(freight_value), '')::numeric(12, 2) as freight_value
from {{ source('olist_raw', 'order_items') }}