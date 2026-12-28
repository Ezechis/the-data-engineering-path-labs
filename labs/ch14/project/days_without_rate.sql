-- On which days did the firm trade, and no dollar rate was published? There should be none.
SELECT DISTINCT t.trade_date
FROM trades AS t
WHERE NOT EXISTS (
    SELECT 1 FROM fx_rate AS r
    WHERE r.rate_date = t.trade_date AND r.currency = 'US DOLLAR'
)
ORDER BY t.trade_date;
