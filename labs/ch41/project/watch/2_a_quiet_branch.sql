-- about: A branch is quiet for longer than it ever is
-- tell: now
-- who minds: its clients. They get no letter, and nobody has their trades
-- page: A branch is quiet
WITH heard AS (             -- the working days on which something came from a branch
    SELECT DISTINCT b.branch, d.day, d.trading_day_no AS number
    FROM fact_trades AS f JOIN dim_branch AS b USING (branch_key) JOIN dim_day AS d USING (day)
    WHERE d.day <= $evening
),
pauses AS (                 -- how long was it quiet before each of them?
    SELECT *, number - lag(number) OVER (PARTITION BY branch ORDER BY number) AS pause FROM heard
),
last_one AS (
    SELECT branch, max(day) AS day, max(number) AS number FROM heard GROUP BY branch
),
usual AS (                  -- the longest pause in the four weeks before it
    SELECT p.branch, max(p.pause) AS longest
    FROM pauses AS p JOIN last_one AS l USING (branch)
    WHERE p.number > l.number - 20
    GROUP BY p.branch
),
today AS (
    SELECT max(trading_day_no) AS number FROM dim_day WHERE day <= $evening
)
SELECT l.branch AS name,
       printf('nothing since %s. That is %d working days, and in the four weeks before it was never more than %d',
              strftime(l.day, '%A, %-d %B'), t.number - l.number, u.longest) AS what
FROM last_one AS l JOIN usual AS u USING (branch), today AS t
WHERE t.number - l.number > 1.5 * u.longest
ORDER BY 1
