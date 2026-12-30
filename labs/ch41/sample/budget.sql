-- The promise: on 19 of 20 evenings, the page is there by 19:30. How many bad evenings are left?
WITH pages AS (
    SELECT evening, CAST(ended_at AS TIME) > '19:30' AS late FROM runs WHERE step = 'page'
)
SELECT evening, late, count(*) FILTER (WHERE late) OVER last_20 AS late_in_20, 1 - late_in_20 AS left_over
FROM pages
WINDOW last_20 AS (ORDER BY evening ROWS 19 PRECEDING)
ORDER BY evening DESC LIMIT 4;
