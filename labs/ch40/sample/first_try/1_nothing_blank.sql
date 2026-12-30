-- about: Every line says what was sold, and for how much
-- looks at: one row
-- if not: put aside
SELECT day, what
FROM mine
WHERE what IS NULL OR naira IS NULL
