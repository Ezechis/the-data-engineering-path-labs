-- Step 1: how many working days did the settlement take?
SELECT days_taken, count(*) AS trades
FROM fact_steps
GROUP BY days_taken
ORDER BY days_taken;

-- Step 2: which ones were late, and which are open?
SELECT trade_id, day_traded, day_noted, day_settled, days_taken, naira
FROM fact_steps
WHERE days_taken > 2 OR days_taken IS NULL
ORDER BY trade_id;

-- Step 3: who came to a branch, and never traded?
SELECT c.client_no, c.client, count(*) AS visits
FROM fact_visits AS v
JOIN dim_client AS c ON c.client_key = v.client_key
WHERE v.client_key NOT IN (SELECT client_key FROM fact_trades)
GROUP BY c.client_no, c.client;

-- Step 4: one table of days, in two roles
SELECT traded.month_name AS traded_in, settled.month_name AS settled_in, count(*) AS trades
FROM fact_steps AS f
JOIN dim_day AS traded ON traded.day = f.day_traded
JOIN dim_day AS settled ON settled.day = f.day_settled
WHERE traded.month <> settled.month
GROUP BY traded.month, traded.month_name, settled.month_name
ORDER BY traded.month;
