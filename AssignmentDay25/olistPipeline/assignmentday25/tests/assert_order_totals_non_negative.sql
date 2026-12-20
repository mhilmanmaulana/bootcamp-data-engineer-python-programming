select
    order_id,
    item_total,
    freight_total,
    payment_total
from {{ ref('fct_orders') }}
where item_total < 0
   or freight_total < 0
   or payment_total < 0