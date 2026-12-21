-- Question: For each week, what share of delivered orders occurred in Evening,
-- and what was SLA compliance inside and outside Evening?
-- This is extension X3 (weekly trend). Only delivered orders are counted.

WITH delivered AS (
    SELECT
        STRFTIME('%W', order_ts) AS calendar_week,
        CAST(STRFTIME('%H', order_ts) AS INTEGER) AS order_hour,
        delivery_minutes
    FROM orders_clean
    WHERE status = 'delivered'
),
weekly AS (
    SELECT
        calendar_week,
        COUNT(*) AS delivered_orders,
        SUM(CASE WHEN order_hour BETWEEN 19 AND 21 THEN 1 ELSE 0 END) AS evening_orders,
        AVG(
            CASE
                WHEN order_hour BETWEEN 19 AND 21
                THEN CASE WHEN delivery_minutes <= 10 THEN 1.0 ELSE 0.0 END
            END
        ) AS evening_compliance,
        AVG(
            CASE
                WHEN order_hour NOT BETWEEN 19 AND 21
                THEN CASE WHEN delivery_minutes <= 10 THEN 1.0 ELSE 0.0 END
            END
        ) AS outside_evening_compliance
    FROM delivered
    GROUP BY calendar_week
)
SELECT
    calendar_week,
    delivered_orders,
    evening_orders,
    ROUND(100.0 * evening_orders / delivered_orders, 2) AS evening_share_pct,
    ROUND(100.0 * evening_compliance, 2) AS evening_compliance_pct,
    ROUND(100.0 * outside_evening_compliance, 2) AS outside_evening_compliance_pct
FROM weekly
ORDER BY calendar_week;
