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
