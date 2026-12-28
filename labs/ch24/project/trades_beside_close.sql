-- How far was the price of each trade from the closing price of that day? One row is a trade.
-- If close is blank, we have no closing price for that share on that day.
SELECT t.trade_id, t.trade_date, t.symbol, t.price_ngn, p.close,
       round((t.price_ngn / p.close - 1) * 100, 2) AS percent_away
FROM trades AS t
LEFT JOIN prices AS p ON p.day = t.trade_date AND p.symbol = t.symbol
ORDER BY t.trade_id;
