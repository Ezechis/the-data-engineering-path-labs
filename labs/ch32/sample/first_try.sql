SELECT city, count(*) AS clients
FROM dim_client
WHERE DATE '2026-03-15' BETWEEN valid_from AND valid_until
GROUP BY city
ORDER BY city;
