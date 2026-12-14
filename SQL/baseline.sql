-- Question: What is overall SLA compliance, by city, and by calendar week?

SELECT
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) AS on_time_orders,
    ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
FROM orders_clean
WHERE status = 'delivered';

-- Compliance by city
SELECT
    city,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) AS on_time_orders,
    ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
FROM orders_clean
WHERE status = 'delivered'
GROUP BY city
ORDER BY city;

-- Compliance by calendar week; %W returns 44 to 47 for this dataset.
SELECT
    STRFTIME('%W', order_ts) AS calendar_week,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) AS on_time_orders,
    ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
FROM orders_clean
WHERE status = 'delivered'
GROUP BY STRFTIME('%W', order_ts)
ORDER BY calendar_week;
