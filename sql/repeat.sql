WITH buyers AS (
    SELECT buyer_id, COUNT(*) AS orders
    FROM fact WHERE status = 'delivered' GROUP BY buyer_id
)
SELECT COUNT(*) AS buyers,
       COUNT(CASE WHEN orders >= 2 THEN 1 END) AS repeat_buyers,
       1.0 * COUNT(CASE WHEN orders >= 2 THEN 1 END) / COUNT(*) AS repeat_rate
FROM buyers
