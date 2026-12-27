WITH customer_orders AS (
            SELECT
                customer_id,
                COUNT(*) AS night_orders
            FROM economics
            WHERE is_night
            GROUP BY customer_id
        )
        SELECT
            COUNT(*) AS night_customers,
            COUNT(*) FILTER (
                WHERE night_orders >= 2
            ) AS repeat_customers,
            ROUND(
                100.0 * COUNT(*) FILTER (
                    WHERE night_orders >= 2
                ) / COUNT(*),
                2
            ) AS repeat_rate_pct
        FROM customer_orders;
