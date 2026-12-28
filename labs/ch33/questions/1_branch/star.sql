SELECT b.branch, sum(f.commission_ngn) AS commission
FROM fact_trades AS f
JOIN dim_branch AS b ON b.branch_key = f.branch_key
GROUP BY b.branch
ORDER BY commission DESC;
