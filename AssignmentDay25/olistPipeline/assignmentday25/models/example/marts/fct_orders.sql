with item_totals as (
    select
        order_id,
        count(*) as item_count,
        sum(price) as item_total,
        sum(freight_value) as freight_total
    from {{ ref('stg_order_items') }}
    group by order_id
),

payment_totals as (
    select
        order_id,
        sum(payment_value) as payment_total
    from {{ ref('stg_order_payments') }}
    group by order_id
)

select
    o.order_id,
    o.customer_id,
    o.order_status,
    o.order_purchase_timestamp,
    coalesce(i.item_count, 0) as item_count,
    coalesce(i.item_total, 0) as item_total,
    coalesce(i.freight_total, 0) as freight_total,
    coalesce(p.payment_total, 0) as payment_total
from {{ ref('stg_orders') }} o
left join item_totals i on o.order_id = i.order_id
left join payment_totals p on o.order_id = p.order_id