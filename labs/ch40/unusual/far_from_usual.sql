-- about: No price moves much more than it usually does
-- looks at: many lists
-- if not: say so
WITH moves AS (
    SELECT day, symbol, 100 * (close - before) / before AS per_cent
    FROM came
    WHERE day <= $day
),
usual AS (
    SELECT day, symbol, per_cent,
           avg(per_cent) OVER last_20 AS middle,
           stddev_samp(per_cent) OVER last_20 AS spread,
           count(*) OVER last_20 AS days
    FROM moves
    WINDOW last_20 AS (PARTITION BY symbol ORDER BY day ROWS BETWEEN 20 PRECEDING AND 1 PRECEDING)
)
SELECT symbol, printf('moved by %.1f per cent', per_cent) AS what
FROM usual
WHERE day = $day
  AND days = 20
  AND abs(per_cent - middle) > 3 * spread
