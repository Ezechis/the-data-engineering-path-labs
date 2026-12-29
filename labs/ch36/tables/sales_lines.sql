-- One row for each trade, with its naira, and with words in place of codes.
SELECT t.trade_id,
       t.trade_date AS day,
       coalesce(b.branch, 'The app') AS branch,
       coalesce(s.sector, 'Not known') AS sector,
       t.quantity * t.price_ngn AS naira,
       t.answered_on
FROM newest_trades AS t
LEFT JOIN branches AS b ON b.branch_code = t.branch_code
LEFT JOIN securities AS s ON s.symbol = t.symbol
