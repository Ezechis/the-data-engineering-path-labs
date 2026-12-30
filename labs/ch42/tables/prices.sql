-- What each share cost at the end of a day.
SELECT day, symbol, close
FROM exchange_list
WHERE deals > 0
