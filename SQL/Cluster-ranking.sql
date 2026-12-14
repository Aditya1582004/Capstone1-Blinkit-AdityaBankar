-- Question: How do dark-store clusters rank from worst to best late rate within each city?
WITH cluster_metrics AS (
    SELECT
        city,
        cluster,
        COUNT(*) AS delivered_orders,
        SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) AS late_orders,
        1.0 * SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) / COUNT(*) AS late_rate,
        100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) / COUNT(*) AS compliance_pct
    FROM orders_clean
    WHERE status = 'delivered'
    GROUP BY city, cluster
), ranked AS (
    SELECT
        city,
        cluster,
        delivered_orders,
        late_orders,
        compliance_pct,
        DENSE_RANK() OVER (PARTITION BY city ORDER BY late_rate DESC) AS late_rate_rank
    FROM cluster_metrics
)
SELECT
    city,
    cluster,
    delivered_orders,
    late_orders,
    ROUND(compliance_pct, 2) AS compliance_pct,
    late_rate_rank
FROM ranked
ORDER BY city, late_rate_rank, cluster;
