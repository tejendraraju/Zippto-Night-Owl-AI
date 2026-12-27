WITH city_margin AS (
            SELECT
                city,
                COUNT(*) AS orders,
                SUM(contribution_margin) AS cm
            FROM economics
            WHERE is_night
            GROUP BY city
        ),
        idle AS (
            SELECT
                city,
                SUM(idle_store_cost) AS idle_cost
            FROM store_calendar
            GROUP BY city
        )
        SELECT
            c.city,
            c.orders,
            ROUND(
                (
                    c.cm - COALESCE(i.idle_cost, 0)
                ) / c.orders,
                2
            ) AS margin_per_order
        FROM city_margin c
        LEFT JOIN idle i
            ON c.city = i.city
        ORDER BY margin_per_order
        LIMIT 1;
