-- Step 1: everything that any list has said about two clients
SELECT h.client_no, s.seen_on, s.name, s.city, left(s.fingerprint, 8) AS fingerprint
FROM hub_client AS h
JOIN sat_client AS s ON s.client_hk = h.client_hk
WHERE h.client_no IN ('0004127', '0020981')
ORDER BY h.client_no, s.seen_on;
