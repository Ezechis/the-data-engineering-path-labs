-- What each branch did on each day.
SELECT day, branch,
       count(*) AS trades,
       sum(naira) AS turnover,
       sum(dollars) AS dollars
FROM trades_valued
GROUP BY day, branch
