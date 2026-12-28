-- Naira by city: as it was on the day of each trade, and as if everybody had always lived where they live now.
-- One row is a city. A blank means that nobody lived there then, or that nobody lives there now.
WITH as_it_was AS (
    SELECT c.city, sum(f.naira) AS naira
    FROM fact_trades AS f
    JOIN dim_client AS c ON c.client_key = f.client_key
    GROUP BY c.city
),
as_it_is AS (
    SELECT newest.city, sum(f.naira) AS naira
    FROM fact_trades AS f
    JOIN dim_client AS c ON c.client_key = f.client_key
    JOIN dim_client AS newest ON newest.client_no = c.client_no AND newest.is_newest
    GROUP BY newest.city
)
SELECT coalesce(w.city, i.city) AS city, w.naira AS as_it_was, i.naira AS as_it_is
FROM as_it_was AS w
FULL JOIN as_it_is AS i ON i.city = w.city
ORDER BY city;
