-- One way to answer the questions of Lab 13, Part B.

-- Question 1: which orders to buy BETAOIL could be carried out at 98.00 naira?
SELECT order_id, client_no, quantity, limit_ngn
FROM orders
WHERE symbol = 'BETAOIL'
  AND side = 'BUY'
  AND (limit_ngn >= 98 OR limit_ngn IS NULL)
ORDER BY order_id;

-- Question 2: how many orders are not marked urgent?
SELECT count(*) AS not_urgent
FROM orders
WHERE note IS NULL OR note NOT ILIKE '%urgent%';

-- Question 3: every client, with a word for the risk profile
SELECT client_no, name,
       CASE risk_profile WHEN 1 THEN 'Cautious' WHEN 2 THEN 'Balanced' WHEN 3 THEN 'Adventurous' END AS profile
FROM clients
ORDER BY client_no;
