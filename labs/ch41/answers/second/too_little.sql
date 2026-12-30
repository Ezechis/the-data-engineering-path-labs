-- about: A branch has far less of the day than it usually has
-- tell: in the morning
-- who minds: its clients
-- page: pages/uneven.md
WITH calendar AS (
    SELECT DISTINCT CAST(begins_at AS DATE) AS day FROM half_hours WHERE begins_at <= $now
),
branches AS (
    SELECT DISTINCT branch FROM lines
),
days AS (                   -- every day beside every branch, whether anything came or not
    SELECT c.day, b.branch, count(l.branch) AS many
    FROM calendar AS c
    CROSS JOIN branches AS b
    LEFT JOIN lines AS l ON CAST(l.arrived_at AS DATE) = c.day AND l.branch = b.branch AND l.arrived_at <= $now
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
