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
