-- about: Every column has something in it
-- looks at: one row
-- if not: put aside
SELECT day, what
FROM mine
WHERE day IS NULL OR what IS NULL OR pieces IS NULL OR price IS NULL OR naira IS NULL
