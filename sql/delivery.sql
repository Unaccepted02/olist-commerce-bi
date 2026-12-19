SELECT is_late, COUNT(*) AS reviewed_orders,
       COUNT(CASE WHEN review_score <= 2 THEN 1 END) AS low_reviews,
       1.0 * COUNT(CASE WHEN review_score <= 2 THEN 1 END) / COUNT(*) AS low_review_rate
FROM fact
WHERE is_late IS NOT NULL AND review_score IS NOT NULL
GROUP BY is_late ORDER BY is_late
