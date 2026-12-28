-- table: hub_client
-- one row is: client_no
-- never blank: first_seen, source
SELECT client_no, min(list_day) AS first_seen, 'front office' AS source
FROM client_lists
GROUP BY client_no
UNION ALL
SELECT client_no, DATE '2026-03-02', 'smaller firm'
FROM smaller_firm_clients
