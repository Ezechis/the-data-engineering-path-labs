-- Step 1: the same money, by the town in which the client lives
SELECT c.city, count(*) AS trades, sum(t.quantity * t.price_ngn) AS naira
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no
GROUP BY c.city
ORDER BY naira DESC;

-- Step 2: what a JOIN to the branches leaves out
SELECT count(*) AS trades, sum(t.quantity * t.price_ngn) AS naira
FROM trades AS t
JOIN trade_branch AS h ON h.trade_id = t.trade_id;

-- Step 3: all of them
SELECT count(*) AS trades, sum(quantity * price_ngn) AS naira
FROM trades;
