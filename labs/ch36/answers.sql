-- Question 1: Which page is behind? One row is a page whose last day is not the last day of the trades.
WITH pages AS (
    SELECT 'sales_page' AS page, max(day) AS last_day FROM sales_page
    UNION ALL
    SELECT 'app_page', max(day) FROM app_page
)
SELECT page, last_day, (SELECT max(trade_date) FROM newest_trades) AS last_trade
FROM pages
WHERE last_day <> last_trade
ORDER BY page;
