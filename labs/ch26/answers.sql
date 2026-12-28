-- The answers to the questions in Part B that need SQL.

-- Question 1: a promise for the statements alone, on each day
SELECT day, count(*) AS statements, count(*) FILTER (WHERE ms > 3000) AS too_slow, too_slow = 0 AS kept
FROM 'work/visits.csv'
WHERE page = 'statement'
GROUP BY day
ORDER BY too_slow DESC, day
LIMIT 3;
