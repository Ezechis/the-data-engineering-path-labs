-- Step 1: how much do our clients hold with us?
SELECT sum(naira) AS naira FROM fact_holdings;

-- Step 2: what was added up there?
SELECT day, count(*) AS rows, sum(naira) AS naira
FROM fact_holdings
GROUP BY day
ORDER BY day;

-- Step 3: commission, by branch
SELECT b.branch, sum(f.commission_ngn) AS commission
FROM fact_trades AS f
JOIN dim_branch AS b ON b.branch_key = f.branch_key
GROUP BY b.branch
ORDER BY commission DESC;

-- Step 4: commission, by sector
SELECT s.sector, sum(f.commission_ngn) AS commission
FROM fact_trades AS f
JOIN dim_security AS s ON s.security_key = f.security_key
GROUP BY s.sector
ORDER BY commission DESC;

-- Step 5: a week in March
SELECT day, weekday, holiday, trading_day, trading_day_no
FROM dim_day
WHERE day BETWEEN DATE '2026-03-16' AND DATE '2026-03-23'
ORDER BY day;

-- Step 6: was May a weak month?
WITH open_days AS (
    SELECT month, count(*) FILTER (trading_day) AS open_days
    FROM dim_day
    GROUP BY month
),
traded AS (
    SELECT d.month, sum(f.naira) AS naira
    FROM fact_trades AS f
    JOIN dim_day AS d ON d.day = f.day
    GROUP BY d.month
)
SELECT o.month, o.open_days, t.naira, CAST(t.naira / o.open_days AS DECIMAL(12,2)) AS per_open_day
FROM open_days AS o
JOIN traded AS t ON t.month = o.month
WHERE o.month BETWEEN DATE '2026-03-01' AND DATE '2026-07-01'
ORDER BY o.month;

-- Step 7: the branches, and one row that is no branch
SELECT * FROM dim_branch ORDER BY branch_key;

-- Step 8: two honest answers
WITH month_ends AS (
    SELECT day, sum(naira) AS naira
    FROM fact_holdings
    GROUP BY day
)
SELECT max(day) AS last_day, max_by(naira, day) AS on_the_last_day,
       CAST(avg(naira) AS DECIMAL(12,2)) AS on_average
FROM month_ends;

-- Step 9: what percentage does Kano earn?
SELECT round(avg(100 * f.commission_ngn / f.naira), 2) AS average_of_percentages,
       round(100 * sum(f.commission_ngn) / sum(f.naira), 2) AS percentage_of_sums
FROM fact_trades AS f
JOIN dim_branch AS b ON b.branch_key = f.branch_key
WHERE b.branch = 'Kano' AND f.commission_ngn IS NOT NULL;

-- Step 10: November, with the two tables joined to each other
SELECT c.client, sum(f.naira) AS traded, sum(h.naira) AS held
FROM fact_trades AS f
JOIN fact_holdings AS h ON h.client_key = f.client_key
JOIN dim_client AS c ON c.client_key = f.client_key
WHERE f.day BETWEEN DATE '2026-11-01' AND DATE '2026-11-30' AND h.day = DATE '2026-11-30'
GROUP BY c.client_key, c.client
ORDER BY held DESC
LIMIT 4;

-- Step 11: November, each table by itself first
WITH traded AS (
    SELECT client_key, sum(naira) AS traded
    FROM fact_trades
    WHERE day BETWEEN DATE '2026-11-01' AND DATE '2026-11-30'
    GROUP BY client_key
),
held AS (
    SELECT client_key, sum(naira) AS held
    FROM fact_holdings
    WHERE day = DATE '2026-11-30'
    GROUP BY client_key
)
SELECT c.client_no, c.client, coalesce(t.traded, 0) AS traded, h.held
FROM held AS h
JOIN dim_client AS c ON c.client_key = h.client_key
LEFT JOIN traded AS t ON t.client_key = h.client_key
ORDER BY held DESC;
