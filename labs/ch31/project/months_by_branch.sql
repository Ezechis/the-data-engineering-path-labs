-- What did each branch earn in each month, and was the month long enough to compare? One row is a branch in a month.
-- trading_days is there because March had four public holidays. Do not add it up over the branches.
SELECT d.month, b.branch,
       sum(f.commission_ngn) AS commission_ngn, sum(f.naira) AS naira, count(*) AS trades,
       (SELECT count(*) FROM dim_day AS e WHERE e.month = d.month AND e.trading_day) AS trading_days
FROM fact_trades AS f
JOIN dim_day AS d ON d.day = f.day
JOIN dim_branch AS b ON b.branch_key = f.branch_key
GROUP BY d.month, b.branch
ORDER BY d.month, b.branch;
