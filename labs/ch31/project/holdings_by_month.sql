-- What did our clients hold with us at the end of each month? One row is a month.
-- Never add these up over the months. It is a level, like the water in a tank.
SELECT f.day, sum(f.naira) AS naira, count(DISTINCT f.client_key) AS clients
FROM fact_holdings AS f
GROUP BY f.day
ORDER BY f.day;
