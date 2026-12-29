-- Question 1: Which days were made more than once, and did it change anything?
SELECT day, count(*) AS runs, count(DISTINCT fingerprint) AS different_pages, min(trades) AS fewest, max(trades) AS most
FROM runs
GROUP BY day
HAVING count(*) > 1
ORDER BY day;
