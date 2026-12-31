-- name: return_rate_by_category  (JOIN + aggregation)
SELECT o.category,
       COUNT(*) AS orders,
       COUNT(r.order_id) AS returns,
       ROUND(100.0 * COUNT(r.order_id) / COUNT(*), 2) AS return_rate_pct
FROM orders o
LEFT JOIN returns r ON r.order_id = o.order_id
GROUP BY o.category
ORDER BY return_rate_pct DESC;

-- name: stores_above_average  (CTE + subquery)
WITH store_rates AS (
    SELECT o.store_id, 100.0 * COUNT(r.order_id) / COUNT(*) AS rate
    FROM orders o
    LEFT JOIN returns r ON r.order_id = o.order_id
    GROUP BY o.store_id
)
SELECT s.store_id, s.zone, ROUND(x.rate, 2) AS return_rate_pct
FROM store_rates x
JOIN stores s ON s.store_id = x.store_id
WHERE x.rate > (SELECT AVG(rate) FROM store_rates)
ORDER BY x.rate DESC;

-- name: top_reason_by_zone  (window function)
WITH counts AS (
    SELECT s.zone, r.reason, COUNT(*) AS returns
    FROM returns r
    JOIN orders o ON o.order_id = r.order_id
    JOIN stores s ON s.store_id = o.store_id
    GROUP BY s.zone, r.reason
)
SELECT zone, reason, returns
FROM (SELECT *, RANK() OVER (PARTITION BY zone ORDER BY returns DESC) AS rnk FROM counts)
WHERE rnk = 1;

-- name: delivery_time_impact  (CASE)
SELECT CASE WHEN o.delivery_minutes <= 7 THEN '1. Up to 7 min'
            WHEN o.delivery_minutes <= 9 THEN '2. 7 to 9 min'
            ELSE '3. Over 9 min' END AS delivery_band,
       COUNT(*) AS orders,
       ROUND(100.0 * COUNT(r.order_id) / COUNT(*), 2) AS return_rate_pct
FROM orders o
LEFT JOIN returns r ON r.order_id = o.order_id
GROUP BY delivery_band
ORDER BY delivery_band;

-- name: putaway_pendency  (returns not put away within 24 hours)
SELECT s.zone,
       COUNT(*) AS returns,
       SUM(r.putaway_hours > 24) AS over_24h,
       ROUND(100.0 * SUM(r.putaway_hours > 24) / COUNT(*), 2) AS pendency_pct
FROM returns r
JOIN orders o ON o.order_id = r.order_id
JOIN stores s ON s.store_id = o.store_id
GROUP BY s.zone
ORDER BY pendency_pct DESC;
