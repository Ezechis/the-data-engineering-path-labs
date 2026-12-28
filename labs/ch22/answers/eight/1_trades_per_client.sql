-- How many trades has each client done, and where can we write to them?
-- One row is a client who has traded.
SELECT t.client_no, count(*) AS trades,
       (SELECT min(e.email) FROM client_emails AS e WHERE e.client_no = t.client_no) AS write_to
FROM trades AS t
GROUP BY t.client_no
ORDER BY t.client_no;
