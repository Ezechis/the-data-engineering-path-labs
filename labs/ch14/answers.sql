-- One way to answer the questions of Lab 14, Part B.

-- Question 1: who has traded, and has no e-mail address?
SELECT c.client_no, c.name, c.city
FROM clients AS c
WHERE EXISTS (SELECT 1 FROM trades AS t WHERE t.client_no = c.client_no)
  AND NOT EXISTS (SELECT 1 FROM client_emails AS e WHERE e.client_no = c.client_no);

-- Question 2: how many lines when each order is put beside its client's addresses?
SELECT count(*) AS lines
FROM orders AS o
JOIN client_emails AS e ON e.client_no = o.client_no;

-- Question 3: every trade of the last week of January, in pounds
SELECT t.trade_id, t.trade_date, r.central AS naira_per_pound,
       CAST(t.quantity * t.price_ngn / r.central AS DECIMAL(12,2)) AS pounds
FROM trades AS t
LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'POUNDS STERLING'
WHERE t.trade_date BETWEEN '2026-01-26' AND '2026-01-30'
ORDER BY t.trade_id;
