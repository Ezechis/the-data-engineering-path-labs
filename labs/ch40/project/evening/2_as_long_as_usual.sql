-- The list has about as many deals as the lists before it. "About" is our own choice: from 60 to 200 per cent
-- of the middle one. A market has loud days and quiet days, so look at these two numbers again in the summer.
-- if not: hold back
WITH days AS (
    SELECT day, sum(deals) AS deals FROM market GROUP BY day
),
usual AS (
    SELECT median(deals) AS deals, count(*) AS days FROM days WHERE day < $evening AND day >= $evening - 30
)
SELECT printf('%d deals, and the middle of the last %d lists is %d', d.deals::BIGINT, u.days, u.deals::BIGINT) AS what
FROM days AS d, usual AS u
WHERE d.day = $evening
  AND u.days >= 3
  AND d.deals NOT BETWEEN 0.6 * u.deals AND 2 * u.deals
