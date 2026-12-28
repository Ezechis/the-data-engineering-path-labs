-- What did a dollar cost on average, over the trades whose rate we know? One row, with one number.
SELECT avg(coalesce(r.central, 0)) AS average_rate
FROM trades AS t
LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR';
