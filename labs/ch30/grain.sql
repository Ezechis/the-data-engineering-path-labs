-- Step 1: the summary that Tunde keeps, in which one row is one branch and one month
CREATE OR REPLACE TABLE branch_months AS
SELECT coalesce(b.branch, 'The app') AS branch,
       CAST(date_trunc('month', t.trade_date) AS DATE) AS month,
       count(*) AS trades,
       sum(t.quantity * t.price_ngn) AS naira,
       count(DISTINCT t.client_no) AS clients
FROM trades AS t
LEFT JOIN trade_branch AS h ON h.trade_id = t.trade_id
LEFT JOIN branches AS b ON b.branch_code = h.branch_code
GROUP BY ALL;

-- Step 2: the rows of Lagos
SELECT month, trades, naira, clients
FROM branch_months
WHERE branch = 'Lagos'
ORDER BY month;

-- Step 3: the year, added up from the months
SELECT sum(trades) AS trades, sum(naira) AS naira, sum(clients) AS clients
FROM branch_months
WHERE branch = 'Lagos';

-- Step 4: the year, asked of the trades
SELECT count(*) AS trades, sum(t.quantity * t.price_ngn) AS naira,
       count(DISTINCT t.client_no) AS clients
FROM trades AS t
JOIN trade_branch AS h ON h.trade_id = t.trade_id
WHERE h.branch_code = 'LAG';
