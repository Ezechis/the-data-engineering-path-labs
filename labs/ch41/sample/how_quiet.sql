-- For how many half hours was each branch quiet, at most, in the four good weeks? (4 to 29 January)
WITH heard AS (
    SELECT l.branch, l.arrived_at, h.number
    FROM lines AS l ASOF JOIN half_hours AS h ON l.arrived_at >= h.begins_at
    WHERE l.arrived_at < '2027-01-30'
),
pauses AS (
    SELECT branch, number - lag(number) OVER (PARTITION BY branch ORDER BY arrived_at) AS pause FROM heard
)
SELECT branch, count(*) AS trades, median(pause) AS usually, max(pause) AS at_most
FROM pauses GROUP BY branch ORDER BY trades DESC;
