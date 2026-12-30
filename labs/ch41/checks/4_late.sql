-- about: The page of the evening is there by 19:30
-- tell: now
-- who minds: everybody who reads it at home, and Emeka first
-- page: pages/late.md
WITH tonight AS (
    SELECT * FROM runs WHERE evening = CAST($now AS DATE) AND began_at <= $now
)
SELECT 'the page' AS name,
       coalesce((SELECT printf('not there. The step "%s" began at %s, and has not ended', step, strftime(began_at, '%H:%M'))
                 FROM tonight WHERE ended_at > $now ORDER BY began_at LIMIT 1),
                'not there, and nothing has begun') AS what
WHERE CAST($now AS TIME) >= '19:30'
  AND CAST($now AS DATE) IN (SELECT CAST(begins_at AS DATE) FROM half_hours)
  AND NOT EXISTS (FROM tonight WHERE step = 'page' AND ended_at <= $now)
