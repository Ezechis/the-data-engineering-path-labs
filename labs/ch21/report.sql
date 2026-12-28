-- January's report: how many trades, what we earned on them, and the dollar's average rate.
-- The brokerage earns 0.45 per cent of each trade, to the nearest kobo.
SELECT count(*) AS trades,
       sum(round(t.quantity * t.price_ngn * 0.0045, 2)) AS earned_ngn,
       avg(r.central) AS average_rate
FROM trades AS t
LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR';
