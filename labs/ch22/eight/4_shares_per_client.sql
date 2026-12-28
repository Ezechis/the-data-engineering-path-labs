-- How many shares has each client traded? One row is a client who has traded.
SELECT c.name, sum(t.quantity) AS shares
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no
GROUP BY c.name
ORDER BY c.name;
