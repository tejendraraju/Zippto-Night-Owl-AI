SELECT
            COUNT(*) - COUNT(DISTINCT order_id)
                AS duplicates_removed
        FROM raw_orders;
