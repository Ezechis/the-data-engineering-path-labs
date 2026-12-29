-- The newest day on each of the two pages, and what they say about it.
SELECT 'sales_page' AS page, day, dayname(day) AS weekday, trades FROM sales_page WHERE day = (SELECT max(day) FROM sales_page)
UNION ALL
SELECT 'app_page', day, dayname(day), trades FROM app_page WHERE day = (SELECT max(day) FROM app_page)
ORDER BY page DESC;
