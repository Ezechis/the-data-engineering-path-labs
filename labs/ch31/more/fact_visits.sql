-- table: fact_visits
-- one row is: day, branch_key, client_key
-- points at: day in dim_day, branch_key in dim_branch, client_key in dim_client
SELECT v.day, b.branch_key, c.client_key
FROM visits AS v
LEFT JOIN dim_branch AS b ON b.branch_code = v.branch_code
LEFT JOIN dim_client AS c ON c.client_no = v.client_no
