-- Which figures should be here and are not? One row is one month, one basket and one comparison. No rows is good.
-- The months run from the first on the list to the last, so a hole in the middle shows too.
WITH months AS (
    SELECT unnest(generate_series(min(month), max(month), INTERVAL 1 MONTH))::DATE AS month FROM inflation
)
SELECT m.month, s.basket, s.compared_with
FROM months AS m
CROSS JOIN inflation_series AS s
WHERE NOT EXISTS (
    SELECT * FROM inflation AS i
    WHERE i.month = m.month AND i.basket = s.basket AND i.compared_with = s.compared_with
)
ORDER BY ALL;
