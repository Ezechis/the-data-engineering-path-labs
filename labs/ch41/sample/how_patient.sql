-- If we ring after so many quiet half hours: how often would it have rung in the good weeks,
-- and when would we have heard of Kano?
WITH heard AS (
    SELECT l.branch, l.arrived_at, h.number
    FROM lines AS l ASOF JOIN half_hours AS h ON l.arrived_at >= h.begins_at
),
pauses AS (
    SELECT branch, arrived_at, number - lag(number) OVER (PARTITION BY branch ORDER BY arrived_at) AS pause FROM heard
),
kano AS (SELECT max(number) AS last FROM heard WHERE branch = 'KAN')
SELECT patience AS ring_after, 
       count(*) FILTER (WHERE pause > patience AND arrived_at < '2027-01-30') AS false_alarms,
       (SELECT begins_at + INTERVAL 30 MINUTE FROM half_hours, kano WHERE number = last + patience + 1) AS kano_heard_at
FROM pauses CROSS JOIN (SELECT unnest([1, 2, 4, 6, 9, 13, 20]) AS patience)
GROUP BY patience ORDER BY patience;
