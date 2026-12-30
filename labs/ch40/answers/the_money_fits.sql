-- about: The money of the day is about the shares times the closing price
-- looks at: one row
-- if not: say so
SELECT symbol, printf('dealt at %.2f on average, and closed at %.2f', naira / shares, close) AS what
FROM came
WHERE day = $day
  AND shares > 0
  AND abs(naira / shares - close) > 0.03 * close
