-- about: No company has two rows
-- looks at: one list
-- if not: put aside
SELECT symbol, 'has ' || count(*) || ' rows' AS what
FROM came
WHERE day = $day
GROUP BY symbol
HAVING count(*) > 1
