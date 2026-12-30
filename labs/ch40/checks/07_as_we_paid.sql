-- about: The closing price is near the price at which we dealt ourselves
-- looks at: another source
-- if not: put aside
SELECT c.symbol, 'closed at ' || c.close || ', and we dealt at ' || o.price_ngn AS what
FROM ours AS o
JOIN came AS c ON c.day = o.day AND c.symbol = o.symbol
WHERE c.day = $day
  AND abs(c.close - o.price_ngn) > 0.02 * o.price_ngn
