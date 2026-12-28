-- What were each week's trades worth, in dollars? One row is a week, named by its Monday.
SELECT week_begins, count(*) AS trades, sum(naira) AS naira,
       CAST(sum(dollars) AS DECIMAL(12,2)) AS dollars,
       count(*) - count(dollars) AS without_a_rate
FROM trades_in_dollars
GROUP BY week_begins
ORDER BY week_begins;
