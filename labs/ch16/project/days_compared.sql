-- Each day's trades in dollars, beside the average of the five trading days before it.
-- days_in_it says how many of the five had a number. The first days have fewer than five.
SELECT trade_date, dollars,
       CAST(avg(dollars) OVER five_before AS DECIMAL(12,2)) AS average_before,
       count(dollars) OVER five_before AS days_in_it
FROM days_in_dollars
WINDOW five_before AS (ORDER BY trade_date ROWS BETWEEN 5 PRECEDING AND 1 PRECEDING)
ORDER BY trade_date;
