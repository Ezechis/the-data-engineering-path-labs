-- January, from the version that was the last one on the evening when January was closed.
.read open.sql
SET VARIABLE closed = (SELECT version FROM month_ends WHERE month = '2027-01');
SELECT coalesce(branch, 'all') AS "January 2027", count(*) AS trades, format('{:,.2f}', sum(naira)) AS naira
FROM trades AT (VERSION => getvariable('closed'))
WHERE day < '2027-02-01'
GROUP BY ROLLUP (branch)
ORDER BY branch IS NULL, branch;
