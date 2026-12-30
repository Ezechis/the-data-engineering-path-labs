-- The page of the evening, for forty-one readers.
WITH turnover AS (
    SELECT day, sum(turnover) AS turnover, sum(dollars) AS dollars
    FROM branch_days
    GROUP BY day
),
owned AS (
    SELECT day, sum(worth) AS owned
    FROM sectors_held
    GROUP BY day
)
SELECT t.day, t.turnover, t.dollars, o.owned
FROM turnover AS t
JOIN owned AS o ON o.day = t.day
