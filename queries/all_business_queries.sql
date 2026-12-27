-- Q1: Total cleaned delivered orders
SELECT COUNT(*) AS delivered_orders
        FROM cleaned_orders;


-- Q2: Net GMV by city since launch
SELECT
            RANK() OVER (
                ORDER BY SUM(net_gmv) DESC
            ) AS city_rank,
            city,
            ROUND(SUM(net_gmv), 2) AS net_gmv
        FROM economics
        GROUP BY city
        ORDER BY city_rank;


-- Q3: Share of night orders
SELECT
            COUNT(*) AS total_orders,
            COUNT(*) FILTER (
                WHERE is_night
            ) AS night_orders,
            ROUND(
                100.0 * COUNT(*) FILTER (
                    WHERE is_night
                ) / COUNT(*),
                2
            ) AS night_share_pct
        FROM economics;


-- Q4: Average order value by hour band
SELECT
            hour_band,
            ROUND(AVG(gmv), 2) AS aov
        FROM economics
        GROUP BY hour_band
        ORDER BY hour_band;


-- Q5: On-time delivery percentage
SELECT
            hour_band,
            ROUND(
                AVG(CAST(on_time AS INTEGER))
                * 100,
                2
            ) AS on_time_pct
        FROM economics
        GROUP BY hour_band
        ORDER BY hour_band;


-- Q6: Contribution margin per order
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


-- Q7: Worst-performing night city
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


-- Q8: Night customer repeat rate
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


-- Q9: Refund rate by hour band
SELECT
            hour_band,
            ROUND(
                SUM(refund_gmv) * 100.0
                / NULLIF(SUM(gmv), 0),
                2
            ) AS refund_rate_pct
        FROM economics
        GROUP BY hour_band
        ORDER BY hour_band;


-- Q10: Duplicate order rows removed
SELECT
            COUNT(*) - COUNT(DISTINCT order_id)
                AS duplicates_removed
        FROM raw_orders;


-- Q11: Raw UTC timestamp rows
SELECT
            COUNT(*) AS utc_rows
        FROM raw_orders
        WHERE CAST(created_at AS VARCHAR)
            LIKE '%Z';


-- Q12: Experiment frequency and relative lift
WITH user_counts AS (
            SELECT
                experiment_group,
                COUNT(DISTINCT customer_id)
                    AS assigned_users
            FROM assignments
            GROUP BY experiment_group
        ),
        order_counts AS (
            SELECT
                experiment_group,
                COUNT(*) AS night_orders
            FROM economics
            WHERE is_night
            GROUP BY experiment_group
        ),
        rates AS (
            SELECT
                u.experiment_group,
                u.assigned_users,
                COALESCE(o.night_orders, 0)
                    AS night_orders,
                COALESCE(o.night_orders, 0)
                    * 1.0 / u.assigned_users
                    AS orders_per_user
            FROM user_counts u
            LEFT JOIN order_counts o
                ON u.experiment_group =
                   o.experiment_group
        )
        SELECT
            experiment_group,
            assigned_users,
            night_orders,
            ROUND(orders_per_user, 4)
                AS orders_per_user,
            ROUND(
                100.0 * (
                    orders_per_user /
                    NULLIF(
                        (
                            SELECT orders_per_user
                            FROM rates
                            WHERE experiment_group =
                                'control'
                        ), 0
                    ) - 1
                ), 2
            ) AS lift_vs_control_pct
        FROM rates
        ORDER BY experiment_group;
