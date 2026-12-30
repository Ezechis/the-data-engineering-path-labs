-- about: Every company has a row, even if nobody dealt in it
-- looks at: one list
-- if not: say so
SELECT symbol, 'is not in the list' AS what
FROM companies
WHERE symbol NOT IN (SELECT symbol FROM came WHERE day = $day)
  AND EXISTS (SELECT 1 FROM came WHERE day = $day)
