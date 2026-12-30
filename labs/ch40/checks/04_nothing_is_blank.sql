-- about: Every column has something in it
-- looks at: one row
-- if not: put aside
SELECT symbol, 'a column is blank' AS what
FROM came
WHERE day = $day
  AND (before IS NULL OR close IS NULL OR shares IS NULL OR deals IS NULL OR naira IS NULL)
