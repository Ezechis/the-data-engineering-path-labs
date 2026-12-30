-- about: A branch is quiet for longer than it ever is
-- tell: now
-- who minds: its clients. They get no letter, and nobody has their trades
-- page: pages/quiet.md
WITH heard AS (             -- each trade, with the number of its half hour
    SELECT l.branch, l.arrived_at, h.number
    FROM lines AS l ASOF JOIN half_hours AS h ON l.arrived_at >= h.begins_at
    WHERE l.arrived_at <= $now
),
pauses AS (                 -- how long was it quiet before this one?
    SELECT *, number - lag(number) OVER (PARTITION BY branch ORDER BY arrived_at) AS pause FROM heard
),
branches AS (
    SELECT branch, max(arrived_at) AS last, max(number) AS last_number, max(pause) AS longest FROM pauses GROUP BY branch
),
clock AS (
    SELECT max(number) AS number FROM half_hours WHERE begins_at + INTERVAL 30 MINUTE <= $now
)
SELECT branch, printf('nothing since %s. That is %d half hours, and it has never been more than %d',
                      strftime(last, '%a %-d %b, %H:%M'), clock.number - last_number, longest) AS what
FROM branches, clock
WHERE clock.number - last_number > 1.5 * longest
