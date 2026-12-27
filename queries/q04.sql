SELECT
            hour_band,
            ROUND(AVG(gmv), 2) AS aov
        FROM economics
        GROUP BY hour_band
        ORDER BY hour_band;
