-- Question: For each project week, what is the Evening share and compliance inside and outside Evening?
WITH classified AS (
    SELECT
        order_id,
        STRFTIME('%W', order_ts) AS calendar_week,
        delivery_minutes,
        CASE
            WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 19 AND 21 THEN 1
            ELSE 0
        END AS is_evening
    FROM orders_clean
    WHERE status = 'delivered'
)
SELECT
    calendar_week,
    COUNT(*) AS delivered_orders,
    SUM(is_evening) AS evening_orders,
    ROUND(100.0 * SUM(is_evening) / COUNT(*), 2) AS evening_share_pct,
    ROUND(100.0 * SUM(CASE WHEN is_evening = 1 AND delivery_minutes <= 10 THEN 1 ELSE 0 END)
        / NULLIF(SUM(is_evening), 0), 2) AS evening_compliance_pct,
    ROUND(100.0 * SUM(CASE WHEN is_evening = 0 AND delivery_minutes <= 10 THEN 1 ELSE 0 END)
        / NULLIF(COUNT(*) - SUM(is_evening), 0), 2) AS outside_evening_compliance_pct
FROM classified
GROUP BY calendar_week
ORDER BY calendar_week;
