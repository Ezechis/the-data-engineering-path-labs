-- What were each day's trades worth, in dollars? One row is a day on which the firm traded.
-- without_a_rate counts the trades that the dollars leave out. It should be 0 on every line.
SELECT t.trade_date, count(*) AS trades,
       sum(t.quantity * t.price_ngn) AS naira,
       CAST(sum(t.quantity * t.price_ngn / r.central) AS DECIMAL(12,2)) AS dollars,
       count(*) - count(r.central) AS without_a_rate
FROM trades AS t
LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR'
GROUP BY t.trade_date
ORDER BY t.trade_date;
