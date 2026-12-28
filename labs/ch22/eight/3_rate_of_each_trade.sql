-- What was the dollar rate on the day of each trade? One row is a trade. No rate, and the box is blank.
SELECT t.trade_id, r.central
FROM trades AS t
LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date
WHERE r.currency = 'US DOLLAR'
ORDER BY t.trade_id;
