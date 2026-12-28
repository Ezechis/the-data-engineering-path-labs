SELECT branch, sum(commission_ngn) AS commission
FROM wide_trades
GROUP BY branch
ORDER BY commission DESC;
