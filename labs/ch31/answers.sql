-- Question 2: on which weekday is there most to do?
WITH open_days AS (
    SELECT weekday, isodow(day) AS place, count(*) AS open_days
    FROM dim_day
    WHERE trading_day AND day <= DATE '2026-12-23'
    GROUP BY weekday, place
),
traded AS (
    SELECT d.weekday, count(*) AS trades
    FROM fact_trades AS f
    JOIN dim_day AS d ON d.day = f.day
    GROUP BY d.weekday
)
SELECT o.weekday, o.open_days, t.trades, round(t.trades / o.open_days, 2) AS per_open_day
FROM open_days AS o
JOIN traded AS t ON t.weekday = o.weekday
ORDER BY o.place;
