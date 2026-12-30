-- January, from the files in the folder.
SELECT coalesce(branch, 'all') AS "January 2027", count(*) AS trades, format('{:,.2f}', sum(naira)) AS naira
FROM 'folder/2027-01-*.parquet'
GROUP BY ROLLUP (branch)
ORDER BY branch IS NULL, branch;
