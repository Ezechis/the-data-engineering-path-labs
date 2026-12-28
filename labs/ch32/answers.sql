-- Question 2: commission by risk profile, as it was and as it is
SELECT 'as it was' AS asked, c.risk_profile, sum(f.commission_ngn) AS commission
FROM fact_trades AS f
JOIN dim_client AS c ON c.client_key = f.client_key
GROUP BY c.risk_profile
UNION ALL
SELECT 'as it is', newest.risk_profile, sum(f.commission_ngn)
FROM fact_trades AS f
JOIN dim_client AS c ON c.client_key = f.client_key
JOIN dim_client AS newest ON newest.client_no = c.client_no AND newest.is_newest
GROUP BY newest.risk_profile
ORDER BY asked DESC, risk_profile;

-- Question 3: how many clients were there at the end of each month?
WITH month_ends AS (
    SELECT max(day) AS day
    FROM dim_day
    WHERE day <= DATE '2026-11-30'
    GROUP BY month
)
SELECT m.day, count(*) AS clients
FROM month_ends AS m
JOIN dim_client AS c ON m.day >= c.valid_from AND m.day < c.valid_until
GROUP BY m.day
ORDER BY m.day;
