SELECT row_number() OVER (ORDER BY branch_code) AS branch_key, branch_code, branch
FROM {{ source('brokerage', 'branches') }}
UNION ALL
SELECT 0, 'APP', 'The app'
