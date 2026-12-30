-- about: A list has come for this day
-- looks at: one list
-- if not: hold back
SELECT NULL AS symbol, 'no list' AS what
WHERE NOT EXISTS (SELECT 1 FROM came WHERE day = $day)
