-- about: The pieces times the price is the money
-- looks at: one row
-- if not: put aside
SELECT day, what
FROM mine
WHERE pieces * price <> naira
