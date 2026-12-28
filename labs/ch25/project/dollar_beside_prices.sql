-- The dollar beside the cost of living: the same month of every year. One row is one year.
WITH dollar AS (
    SELECT CAST(date_trunc('month', rate_date) AS DATE) AS month, avg(central) AS naira
    FROM rate_once
    WHERE currency = 'US DOLLAR'
    GROUP BY ALL
)
SELECT i.month, CAST(d.naira AS DECIMAL(12,2)) AS dollar,
       CAST(100 * (d.naira / y.naira - 1) AS DECIMAL(6,1)) AS dollar_up,
       i.percent AS prices_up, f.percent AS food_up
FROM inflation AS i
LEFT JOIN inflation AS f ON f.month = i.month AND f.compared_with = i.compared_with AND f.basket = 'food'
LEFT JOIN dollar AS d ON d.month = i.month
LEFT JOIN dollar AS y ON y.month = i.month - INTERVAL 1 YEAR
WHERE i.basket = 'all items' AND i.compared_with = 'a year before'
  AND month(i.month) = (SELECT month(max(month)) FROM inflation)
ORDER BY i.month;
