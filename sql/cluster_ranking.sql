-- Question: Which dark-store clusters have the highest late-delivery rate within each city?
-- Run against orders_clean.csv loaded as the SQLite table orders_clean.
-- Rank 1 is the highest late rate in each city. Only delivered orders are counted.

WITH cluster_metrics AS (
    SELECT
        city,
        cluster,
        COUNT(*) AS delivered_orders,
        SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) AS late_orders,
        AVG(CASE WHEN delivery_minutes > 10 THEN 1.0 ELSE 0.0 END) AS late_rate,
        AVG(CASE WHEN delivery_minutes <= 10 THEN 1.0 ELSE 0.0 END) AS compliance
    FROM orders_clean
    WHERE status = 'delivered'
    GROUP BY city, cluster
),
ranked_clusters AS (
    SELECT
        city,
        cluster,
        delivered_orders,
        late_orders,
        ROUND(100.0 * compliance, 2) AS compliance_pct,
        ROUND(100.0 * late_rate, 2) AS late_rate_pct,
        DENSE_RANK() OVER (
            PARTITION BY city
            ORDER BY late_rate DESC
        ) AS late_rate_rank
    FROM cluster_metrics
)
SELECT
    city,
    cluster,
    delivered_orders,
    late_orders,
    compliance_pct,
    late_rate_pct,
    late_rate_rank
FROM ranked_clusters
ORDER BY city, late_rate_rank, cluster;
