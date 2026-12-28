-- Step 1: how many trades did each branch handle?
SELECT coalesce(b.branch, 'The app') AS branch, count(*) AS trades
FROM trades AS t
LEFT JOIN trade_branch AS h ON h.trade_id = t.trade_id
LEFT JOIN branches AS b ON b.branch_code = h.branch_code
GROUP BY b.branch
ORDER BY trades DESC;

-- Step 2: how much money went through each branch?
SELECT coalesce(b.branch, 'The app') AS branch, sum(t.quantity * t.price_ngn) AS naira
FROM trades AS t
LEFT JOIN trade_branch AS h ON h.trade_id = t.trade_id
LEFT JOIN branches AS b ON b.branch_code = h.branch_code
GROUP BY b.branch
ORDER BY naira DESC;

-- Step 3: how much did the firm earn through each branch?
WITH numbered AS (
    SELECT trade_id, commission_ngn,
           row_number() OVER (PARTITION BY trade_id ORDER BY note_no DESC) AS place
    FROM contract_notes
)
SELECT coalesce(b.branch, 'The app') AS branch, sum(n.commission_ngn) AS commission
FROM trades AS t
LEFT JOIN trade_branch AS h ON h.trade_id = t.trade_id
LEFT JOIN branches AS b ON b.branch_code = h.branch_code
LEFT JOIN numbered AS n ON n.trade_id = t.trade_id AND n.place = 1
GROUP BY b.branch
ORDER BY commission DESC;
