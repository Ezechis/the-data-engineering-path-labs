-- table: sat_branch
-- one row is: branch_code, true_from
-- points at: branch_code in hub_branch
SELECT branch_code, DATE '2026-01-01' AS true_from, branch FROM branches
