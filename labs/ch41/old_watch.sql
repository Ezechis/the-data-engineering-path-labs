-- What the old program sent between Wednesday 3 February, 17:00, and Monday morning, 15 February.
-- It looks every half hour, from six to ten, on every day of the week, and says each time what it finds.
CREATE OR REPLACE TABLE messages AS
WITH looks AS (
    SELECT seen_at AS moment, CAST(seen_at AS DATE) AS day FROM disk
    WHERE seen_at BETWEEN '2027-02-03 17:00' AND '2027-02-15 09:20'
      AND CAST(seen_at AS TIME) BETWEEN '06:00' AND '22:00'
),
days AS (
    SELECT DISTINCT CAST(begins_at AS DATE) AS day FROM half_hours
),
pairs AS (                                       -- each working day, and the one before it
    SELECT day, lag(day) OVER (ORDER BY day) AS before FROM days
),
counted AS (                                     -- how many trades were there at this time, today and on the day before?
    SELECT moment, p.day, p.before,
           (SELECT count(*) FROM lines WHERE CAST(arrived_at AS DATE) = p.day AND arrived_at <= moment) AS today,
           (SELECT count(*) FROM lines WHERE CAST(arrived_at AS DATE) = p.before AND arrived_at <= moment - (p.day - p.before) * INTERVAL 1 DAY) AS yesterday
    FROM looks JOIN pairs AS p USING (day)
    WHERE CAST(moment AS TIME) BETWEEN '08:30' AND '16:00'
),
by_branch AS (
    SELECT CAST(arrived_at AS DATE) AS day, branch, count(*) AS many FROM lines GROUP BY ALL
)
SELECT moment, 'disk' AS about, printf('WARN disk %.1f', per_cent) AS words FROM looks JOIN disk ON seen_at = moment WHERE per_cent > 80
UNION ALL
SELECT moment, 'letters', printf('WARN letters %d', count(*)) FROM looks JOIN letters ON written_at <= moment AND (sent_at IS NULL OR sent_at > moment) GROUP BY moment HAVING count(*) > 40
UNION ALL
SELECT moment, 'fewer trades', printf('WARN lines %d < %d', today, yesterday) FROM counted WHERE today < yesterday
UNION ALL
SELECT r.began_at, 'slower', printf('WARN step=%s %d s > %d s', r.step, date_diff('second', r.began_at, r.ended_at), date_diff('second', b.began_at, b.ended_at))
FROM runs AS r JOIN pairs AS p ON r.evening = p.day JOIN runs AS b ON b.evening = p.before AND b.step = r.step
WHERE r.evening >= '2027-02-03' AND date_diff('second', r.began_at, r.ended_at) > date_diff('second', b.began_at, b.ended_at)
UNION ALL
SELECT p.day + INTERVAL 17 HOUR, 'a branch', printf('WARN branch=%s lines=0', y.branch)
FROM pairs AS p JOIN by_branch AS y ON y.day = p.before LEFT JOIN by_branch AS t ON t.day = p.day AND t.branch = y.branch
WHERE t.branch IS NULL AND p.day BETWEEN '2027-02-03' AND '2027-02-14';

SELECT about, count(*) AS messages FROM messages GROUP BY GROUPING SETS ((about), ()) ORDER BY about NULLS LAST;
