SELECT city, sum(naira) AS naira
FROM wide_trades
GROUP BY city
ORDER BY city;
