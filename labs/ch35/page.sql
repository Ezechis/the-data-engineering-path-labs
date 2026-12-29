-- One day of the sales page: one row for each branch and share.
SELECT trade_date AS day, coalesce(branch_code, 'APP') AS branch, symbol,
       count(*) AS trades, sum(quantity * price_ngn) AS naira
FROM office.trades
WHERE trade_date = $day
GROUP BY ALL
ORDER BY ALL
