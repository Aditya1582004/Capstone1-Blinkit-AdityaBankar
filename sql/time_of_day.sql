-- Question: How does 10-minute SLA compliance vary by time of day?
-- Run against orders_clean.csv loaded as the SQLite table orders_clean.
-- Morning 07–10, Midday 11–14, Afternoon 15–18, Evening 19–21, Night 22–23.
-- Only delivered orders are counted. Late means delivery_minutes > 10.

WITH delivered AS (
    SELECT
        order_id,
        delivery_minutes,
        CAST(STRFTIME('%H', order_ts) AS INTEGER) AS order_hour
    FROM orders_clean
    WHERE status = 'delivered'
),
classified AS (
    SELECT
        CASE
            WHEN order_hour BETWEEN 7 AND 10 THEN 'Morning'
            WHEN order_hour BETWEEN 11 AND 14 THEN 'Midday'
            WHEN order_hour BETWEEN 15 AND 18 THEN 'Afternoon'
            WHEN order_hour BETWEEN 19 AND 21 THEN 'Evening'
            WHEN order_hour BETWEEN 22 AND 23 THEN 'Night'
        END AS day_part,
        delivery_minutes
    FROM delivered
)
SELECT
    day_part,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) AS late_orders,
    ROUND(
        100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END)
        / COUNT(*), 2
    ) AS compliance_pct
FROM classified
WHERE day_part IS NOT NULL
GROUP BY day_part
ORDER BY CASE day_part
    WHEN 'Morning' THEN 1
    WHEN 'Midday' THEN 2
    WHEN 'Afternoon' THEN 3
    WHEN 'Evening' THEN 4
    WHEN 'Night' THEN 5
END;
