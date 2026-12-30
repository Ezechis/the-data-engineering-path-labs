-- about: A branch has far more of the day than it usually has
-- tell: in the morning
-- who minds: whoever is paid by branch, at the end of the month
-- page: pages/uneven.md
WITH days AS (
    SELECT CAST(arrived_at AS DATE) AS day, branch, count(*) AS many
    FROM lines
    WHERE arrived_at <= $now
    GROUP BY ALL
),
shares AS (
    SELECT *, many / sum(many) OVER (PARTITION BY day) AS share, sum(many) OVER (PARTITION BY day) AS all_of_them FROM days
),
usual AS (
    SELECT branch, median(share) AS share FROM shares WHERE day < CAST($now AS DATE) GROUP BY branch
)
SELECT s.branch, printf('%d of %d trades today. That is %.0f per cent, and usually it is %.0f', s.many, s.all_of_them, 100 * s.share, 100 * u.share) AS what
FROM shares AS s JOIN usual AS u USING (branch)
WHERE s.day = CAST($now AS DATE)
  AND s.all_of_them >= 30
  AND s.share > 2 * u.share
