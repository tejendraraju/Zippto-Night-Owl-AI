SELECT
            COUNT(*) AS utc_rows
        FROM raw_orders
        WHERE CAST(created_at AS VARCHAR)
            LIKE '%Z';
