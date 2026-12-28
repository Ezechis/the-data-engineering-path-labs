-- Things that go wrong on purpose.

-- Step 1: count only those who stayed to the end
SELECT 'everybody' AS counted, quantile_disc(ms, 0.99) AS of_100_99, max(ms) AS the_slowest
FROM 'work/visits.csv' WHERE day = '2026-03-31'
UNION ALL
SELECT 'only up to 5 seconds', quantile_disc(ms, 0.99), max(ms)
FROM 'work/visits.csv' WHERE day = '2026-03-31' AND ms <= 5000;

-- Step 2: a promise that nobody can break
SELECT day, round(avg(ms)) AS average_ms, average_ms <= 2000 AS kept
FROM 'work/visits.csv'
GROUP BY day
ORDER BY average_ms DESC
LIMIT 1;
