-- Step 1: where did Tamuno Briggs live on 31 May? It depends on when you ask
WITH said AS (
    SELECT 'Port Harcourt' AS city, DATE '2026-01-01' AS true_from, DATE '2026-01-01' AS told_on
    UNION ALL
    SELECT new_value, true_from, told_on
    FROM slips
    WHERE client_no = '0047720' AND what = 'city'
),
asked AS (
    SELECT * FROM (VALUES (DATE '2026-06-01'), (DATE '2026-12-28')) AS v (asked_on)
)
SELECT a.asked_on, max_by(s.city, s.true_from) AS city_on_31_may
FROM asked AS a
JOIN said AS s ON s.told_on <= a.asked_on AND s.true_from <= DATE '2026-05-31'
GROUP BY a.asked_on
ORDER BY a.asked_on;

-- Step 2: one step back, and no further
WITH steps AS (
    SELECT client_no, client, city, valid_until,
           lag(city) OVER (PARTITION BY client_no ORDER BY valid_from) AS city_before
    FROM dim_client
)
SELECT client_no, client, city, city_before
FROM steps
WHERE valid_until = DATE '9999-12-31' AND city_before <> city
ORDER BY client_no;
