-- How many orders has each client placed? One row is a client, also one who has placed none.
SELECT c.client_no, count(o.order_id) AS orders
FROM clients AS c
LEFT JOIN orders AS o ON o.client_no = c.client_no
GROUP BY c.client_no
ORDER BY c.client_no;
