SELECT
            RANK() OVER (
                ORDER BY SUM(net_gmv) DESC
            ) AS city_rank,
            city,
            ROUND(SUM(net_gmv), 2) AS net_gmv
        FROM economics
        GROUP BY city
        ORDER BY city_rank;
