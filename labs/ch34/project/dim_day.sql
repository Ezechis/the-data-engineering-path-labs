-- table: dim_day
-- one row is: day
-- never blank: month, month_name, weekday, trading_day, trading_day_no
WITH every_day AS (
    -- From the first day that we know, to the end of the month of the last trade.
    SELECT CAST(unnest(generate_series(DATE '2026-01-01', (SELECT last_day(max(trade_date)) FROM trades), INTERVAL 1 DAY)) AS DATE) AS day
),
known AS (
    SELECT e.day, h.name AS holiday,
           isodow(e.day) <= 5 AND h.name IS NULL AS trading_day
    FROM every_day AS e
    LEFT JOIN public_holidays AS h ON h.day = e.day
)
SELECT day,
       CAST(date_trunc('month', day) AS DATE) AS month,
       monthname(day) AS month_name,
       dayname(day) AS weekday,
       holiday,
       trading_day,
       count(*) FILTER (trading_day) OVER (ORDER BY day) AS trading_day_no
FROM known
