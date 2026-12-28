-- Step 1: the commission of our company in Kano
SELECT c.client, sum(f.commission_ngn) AS commission
FROM fact_trades AS f
JOIN dim_client AS c ON c.client_key = f.client_key
WHERE c.client_no = '0020981'
GROUP BY c.client
ORDER BY c.client;
