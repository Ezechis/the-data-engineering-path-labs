-- about: Where we dealt ourselves, somebody dealt
-- looks at: another source
-- if not: hold back
SELECT o.symbol, 'we dealt in it, and the list says that nobody did' AS what
FROM ours AS o
JOIN came AS c ON c.day = o.day AND c.symbol = o.symbol
WHERE c.day = $day
  AND c.deals = 0
