-- One row for each month and branch. The app counts as a branch here, so that no trade gets lost.
SELECT date_trunc('month', day)::DATE AS month, branch, count(*) AS trades, sum(naira) AS naira
FROM {{ ref('sales_lines') }}
GROUP BY ALL
