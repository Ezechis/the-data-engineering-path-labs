SELECT c.city, sum(f.naira) AS naira
FROM fact_trades AS f
JOIN dim_client AS c ON c.client_key = f.client_key
GROUP BY c.city
ORDER BY c.city;
