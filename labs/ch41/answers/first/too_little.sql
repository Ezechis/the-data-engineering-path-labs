-- about: A branch has far less of the day than it usually has
-- tell: in the morning
-- who minds: its clients
-- page: pages/uneven.md
WITH days AS (
    SELECT CAST(arrived_at AS DATE) AS day, branch, count(*) AS many
    FROM lines
    WHERE arrived_at <= $now
    GROUP BY ALL
),
shares AS (
    SELECT *, sum(many) OVER (PARTITION BY day) AS all_of_them, many / all_of_them AS share FROM days
),
usual AS (
    SELECT branch, median(share) AS share FROM shares WHERE day < CAST($now AS DATE) GROUP BY branch
)
SELECT s.branch, printf('%d of %d trades today. Usually it has %.0f per cent', s.many, s.all_of_them, 100 * u.share) AS what
FROM shares AS s JOIN usual AS u USING (branch)
WHERE s.day = CAST($now AS DATE) AND s.all_of_them >= 30 AND s.share < u.share / 3
