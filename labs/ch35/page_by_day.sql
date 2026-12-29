-- The sales page, as the head of sales sees it.
SELECT day, dayname(day) AS weekday, sum(trades)::INTEGER AS trades, sum(naira) AS naira
FROM sales
GROUP BY day
ORDER BY day;
