WITH item AS (
    SELECT order_id, COUNT(*) AS items,
           ROUND(SUM(price), 2) AS item_gmv, ROUND(SUM(freight_value), 2) AS freight
    FROM items GROUP BY order_id
), payment AS (
    SELECT order_id, ROUND(SUM(payment_value), 2) AS paid
    FROM payments GROUP BY order_id
), ranked_review AS (
    SELECT order_id, review_score,
           ROW_NUMBER() OVER (
               PARTITION BY order_id
               ORDER BY review_answer_timestamp DESC, review_creation_date DESC,
                        review_id DESC, review_score DESC
           ) AS position
    FROM reviews WHERE review_score BETWEEN 1 AND 5
)
SELECT o.order_id, c.customer_unique_id AS buyer_id, c.customer_state AS state,
       DATE(o.order_purchase_timestamp) AS purchase_date, o.order_status AS status,
       COALESCE(i.items, 0) AS items, COALESCE(i.item_gmv, 0) AS item_gmv,
       COALESCE(i.freight, 0) AS freight, p.paid, r.review_score,
       CASE WHEN o.order_status = 'delivered'
            THEN DATE(o.order_delivered_customer_date) > DATE(o.order_estimated_delivery_date)
       END AS is_late
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
LEFT JOIN item i ON i.order_id = o.order_id
LEFT JOIN payment p ON p.order_id = o.order_id
LEFT JOIN ranked_review r ON r.order_id = o.order_id AND r.position = 1
ORDER BY o.order_id
