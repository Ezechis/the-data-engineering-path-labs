-- Step 1: one bill of 1,000,000 naira for the whole firm, shared out in three ways
WITH by_branch AS (
    SELECT branch, count(*) AS trades, sum(naira) AS naira
    FROM trade_report
    GROUP BY branch
)
SELECT branch,
       CAST(1000000 / count(*) OVER () AS DECIMAL(12,2)) AS equally,
       CAST(1000000 * trades / sum(trades) OVER () AS DECIMAL(12,2)) AS by_trades,
       CAST(1000000 * naira / sum(naira) OVER () AS DECIMAL(12,2)) AS by_naira
FROM by_branch
ORDER BY branch;
