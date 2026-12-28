-- Break it on purpose, Chapter 15.

-- Step 1: groups made by the name
SELECT c.name, count(*) AS trades
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no
GROUP BY c.name
ORDER BY trades DESC, c.name;

-- Step 2: totals after a join that doubles
SELECT t.client_no, count(*) AS trades, sum(t.quantity * t.price_ngn) AS naira
FROM trades AS t
JOIN client_emails AS e ON e.client_no = t.client_no
WHERE t.client_no IN ('0004127', '0020981')
GROUP BY t.client_no
ORDER BY t.client_no;

-- Step 3: blanks turned into zeros before the average
SELECT CAST(avg(coalesce(limit_ngn, 0)) AS DECIMAL(10,2)) AS average_limit FROM orders;
