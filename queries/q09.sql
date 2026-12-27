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
