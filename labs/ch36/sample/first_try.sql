-- One row for each month and branch.
SELECT date_trunc('month', day)::DATE AS month, branch, count(*) AS trades, sum(naira) AS naira
FROM sales_lines
GROUP BY ALL
