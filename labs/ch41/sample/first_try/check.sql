-- about: The light has not come back
-- tell: now
-- who minds: everybody
-- page: page.md
SELECT 'the light' AS name, 'it is dark' AS what
FROM came
HAVING max(came_at) < $now - INTERVAL 6 HOUR
