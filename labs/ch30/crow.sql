-- Step 1: how many notes can one trade have?
WITH notes AS (
    SELECT t.trade_id, count(n.note_no) AS notes
    FROM trades AS t
    LEFT JOIN contract_notes AS n ON n.trade_id = t.trade_id
    GROUP BY t.trade_id
)
SELECT notes, count(*) AS trades
FROM notes
GROUP BY notes
ORDER BY notes;

-- Step 2: how many branches can one trade have?
WITH branches_of AS (
    SELECT t.trade_id, count(h.branch_code) AS branches
    FROM trades AS t
    LEFT JOIN trade_branch AS h ON h.trade_id = t.trade_id
    GROUP BY t.trade_id
)
SELECT branches, count(*) AS trades
FROM branches_of
GROUP BY branches
ORDER BY branches;
