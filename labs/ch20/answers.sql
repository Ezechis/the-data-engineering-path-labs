-- One way to do Part B of Lab 20.

-- Question 1: which of these reads the least?
EXPLAIN ANALYZE SELECT count(*) AS trades FROM trades WHERE client_no = '0004127';
EXPLAIN ANALYZE SELECT count(*) AS trades FROM trades WHERE client_no LIKE '%4127';
EXPLAIN ANALYZE SELECT count(*) AS trades FROM trades WHERE trade_id = 'T-1234567';
EXPLAIN ANALYZE SELECT count(*) AS trades FROM trades WHERE quantity = 500;

-- Question 2: sell a seat once
CREATE TABLE seats (seat_no INTEGER PRIMARY KEY, passenger VARCHAR);
INSERT INTO seats VALUES (13, 'Obinna Kalu'), (14, NULL);
UPDATE seats SET passenger = 'Yetunde Cole' WHERE seat_no = 14 AND passenger IS NULL RETURNING seat_no;
UPDATE seats SET passenger = 'Osaze Ogbebor' WHERE seat_no = 14 AND passenger IS NULL RETURNING seat_no;
SELECT * FROM seats ORDER BY seat_no;

-- Question 3: one question for all the clients in Jos
SELECT t.client_no, count(*) AS trades, sum(t.quantity * t.price_ngn) AS worth_ngn
FROM clients AS c
JOIN trades AS t ON t.client_no = c.client_no
WHERE c.city = 'Jos'
GROUP BY t.client_no
ORDER BY worth_ngn DESC, t.client_no
LIMIT 5;
