-- Break it on purpose, Chapter 16.

-- Step 1: the five-rate average from 19 January, with the days chosen too early
SELECT rate_date,
       CAST(avg(central) OVER (ORDER BY rate_date ROWS BETWEEN 4 PRECEDING AND CURRENT ROW)
            AS DECIMAL(12,2)) AS average
FROM fx_rate
WHERE currency = 'US DOLLAR' AND rate_date >= '2026-01-19'
ORDER BY rate_date
LIMIT 5;

-- Step 2: the same, with the days chosen at the end
WITH averages AS (
    SELECT rate_date,
           CAST(avg(central) OVER (ORDER BY rate_date ROWS BETWEEN 4 PRECEDING AND CURRENT ROW)
                AS DECIMAL(12,2)) AS average
    FROM fx_rate
    WHERE currency = 'US DOLLAR'
)
SELECT rate_date, average FROM averages
WHERE rate_date >= '2026-01-19'
ORDER BY rate_date
LIMIT 5;

-- Step 3: a running total in the order of the day
SELECT trade_id, trade_date, quantity,
       sum(quantity) OVER (ORDER BY trade_date) AS so_far
FROM trades
ORDER BY trade_id
LIMIT 6;

-- Step 4: a rule that never loses
WITH dollar AS (
    SELECT rate_date, central, lead(central) OVER (ORDER BY rate_date) AS day_after
    FROM fx_rate
    WHERE currency = 'US DOLLAR'
)
SELECT rate_date, central, day_after,
       CASE WHEN day_after > central THEN 'BUY' ELSE 'WAIT' END AS advice
FROM dollar
WHERE rate_date BETWEEN '2026-01-22' AND '2026-01-28'
ORDER BY rate_date;
