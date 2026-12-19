SELECT SUBSTR(purchase_date, 1, 7) AS purchase_month, COUNT(*) AS delivered_orders,
       ROUND(SUM(item_gmv), 2) AS item_gmv, ROUND(SUM(freight), 2) AS freight,
       ROUND(SUM(item_gmv) / COUNT(*), 2) AS item_aov
FROM fact WHERE status = 'delivered'
GROUP BY purchase_month ORDER BY purchase_month
