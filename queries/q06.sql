WITH band AS (
            SELECT
                hour_band,
                COUNT(*) AS orders,
                SUM(contribution_margin) AS cm
            FROM economics
            GROUP BY hour_band
        ),
        idle AS (
            SELECT
                SUM(idle_store_cost) AS idle_cost
            FROM store_calendar
        )
        SELECT
            hour_band,
            orders,
            ROUND(
                (
                    cm - CASE
                        WHEN hour_band = 'Night'
                        THEN idle_cost
                        ELSE 0
                    END
                ) / orders,
                2
            ) AS margin_per_order
        FROM band
        CROSS JOIN idle
        ORDER BY hour_band;
