-- Every trade once, beside the dollar rate of its day. One row is a trade.
-- If a day has no rate, the last two columns are blank, and the trade is still here.
SELECT t.trade_id, t.trade_date,
       CAST(t.quantity * t.price_ngn AS DECIMAL(12,2)) AS naira,
       r.central AS naira_per_dollar,
       CAST(t.quantity * t.price_ngn / r.central AS DECIMAL(12,2)) AS dollars
FROM trades AS t
LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR'
ORDER BY t.trade_id;
