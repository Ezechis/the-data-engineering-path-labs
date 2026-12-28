-- Who traded in January 2026?
SELECT DISTINCT name, city
FROM clients
WHERE client_no NOT IN (SELECT client_no FROM trades WHERE trade_date > '2026-01-31')
ORDER BY name, city;
