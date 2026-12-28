SELECT city, count(*) AS clients
FROM dim_client
WHERE DATE '2026-03-15' >= valid_from
  AND DATE '2026-03-15' < valid_until
GROUP BY city
ORDER BY city;
