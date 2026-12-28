-- Step 1: the same report, with one word less
CREATE OR REPLACE TABLE short_report AS
SELECT t.trade_id, b.branch, c.name AS client, t.quantity * t.price_ngn AS naira
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no
JOIN trade_branch AS h ON h.trade_id = t.trade_id
JOIN branches AS b ON b.branch_code = h.branch_code;

-- Step 2: is a trade missing?
SELECT count(*) AS lost, sum(quantity * price_ngn) AS naira
FROM trades
WHERE trade_id NOT IN (SELECT trade_id FROM short_report);

-- Step 3: our best clients, by name
SELECT client, sum(commission_ngn) AS commission
FROM trade_report
GROUP BY client
ORDER BY commission DESC
LIMIT 3;

-- Step 4: our best clients, by number
SELECT client_no, client, sum(commission_ngn) AS commission
FROM trade_report
GROUP BY client_no, client
ORDER BY commission DESC
LIMIT 3;
