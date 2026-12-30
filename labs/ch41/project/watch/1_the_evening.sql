-- about: The evening is made by half past seven
-- tell: now
-- who minds: everybody who reads our tables in the morning
-- page: The evening is not made
WITH newest AS (
    SELECT max(evening) AS evening FROM runs
)
SELECT 'the evening' AS name,
       coalesce(printf('the last one that was made is %s', strftime(evening, '%A, %-d %B')), 'none was ever made') AS what
FROM newest
WHERE evening IS NULL OR evening < $evening
