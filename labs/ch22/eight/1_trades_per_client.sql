-- How many trades has each client done, and where can we write to them?
-- One row is a client who has traded.
SELECT t.client_no, count(*) AS trades, min(e.email) AS write_to
FROM trades AS t
JOIN client_emails AS e ON e.client_no = t.client_no
GROUP BY t.client_no
ORDER BY t.client_no;
