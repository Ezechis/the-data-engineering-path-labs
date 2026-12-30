-- about: No price moves by more than ten per cent in a day. That is a rule of the exchange
-- looks at: one row
-- if not: put aside
SELECT symbol, before || ' became ' || close AS what
FROM came
WHERE day = $day
  AND abs(close - before) > 0.10 * before + 0.01
