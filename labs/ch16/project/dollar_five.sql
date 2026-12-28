-- The dollar on each day of the trades, and its average over the last five rates.
-- The averages are worked out over the whole list first. The days are chosen at the end.
WITH averages AS (
    SELECT rate_date, central,
           CAST(avg(central) OVER last_five AS DECIMAL(12,2)) AS average,
           count(*) OVER last_five AS rates,
           min(rate_date) OVER last_five AS since
    FROM rate_once
    WHERE currency = 'US DOLLAR'
    WINDOW last_five AS (ORDER BY rate_date ROWS BETWEEN 4 PRECEDING AND CURRENT ROW)
)
SELECT * FROM averages
WHERE rate_date BETWEEN '2026-01-12' AND '2026-01-30'
ORDER BY rate_date;
