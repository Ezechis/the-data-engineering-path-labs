-- about: The light has been away for longer than it ever is
-- tell: now
-- who minds: my aunt, whose medicine is in the fridge
-- page: page.md
WITH gaps AS (
    SELECT came_at, came_at - lag(came_at) OVER (ORDER BY came_at) AS gap FROM came WHERE came_at <= $now
)
SELECT 'the light' AS name, printf('it came last on %s', strftime(max(came_at), '%A at %H:%M')) AS what
FROM gaps
HAVING count(*) >= 5 AND $now - max(came_at) > 1.25 * max(gap)
