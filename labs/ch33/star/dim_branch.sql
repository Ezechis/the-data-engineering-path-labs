-- table: dim_branch
-- one row is: branch_key
-- never blank: branch_code, branch
SELECT row_number() OVER (ORDER BY branch_code) AS branch_key, branch_code, branch
FROM branches
UNION ALL
SELECT 0, 'APP', 'The app'
