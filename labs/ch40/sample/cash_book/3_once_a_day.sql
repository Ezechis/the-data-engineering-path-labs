-- about: A thing stands in the book once a day
-- looks at: the whole file
-- if not: put aside
SELECT day, what
FROM mine
GROUP BY day, what
HAVING count(*) > 1
