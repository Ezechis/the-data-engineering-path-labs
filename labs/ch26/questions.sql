-- The questions of Chapter 26, step by step. First run: python3 make_visits.py

-- Step 1: how long does a client wait, on average?
SELECT count(*) AS visits, round(avg(ms)) AS average_ms
FROM 'work/visits.csv';

-- Step 2: and who waited longer than two seconds?
SELECT day, count(*) AS waited, min(clock) AS first_one, max(clock) AS last_one, round(avg(ms)) AS average_ms
FROM 'work/visits.csv'
WHERE ms > 2000
GROUP BY day;

-- Step 3: how many visits took how long?
SELECT CASE WHEN ms < 50 THEN 50 WHEN ms < 100 THEN 100 WHEN ms < 200 THEN 200
            WHEN ms < 500 THEN 500 WHEN ms < 1000 THEN 1000 ELSE 12000 END AS under_ms,
       count(*) AS visits, bar(count(*), 0, 15000, 30) AS picture
FROM 'work/visits.csv'
GROUP BY under_ms
ORDER BY under_ms;

-- Step 4: stand them in a row, and look at four places
SELECT quantile_disc(ms, 0.50) AS half, quantile_disc(ms, 0.95) AS of_100_95,
       quantile_disc(ms, 0.99) AS of_100_99, max(ms) AS the_slowest
FROM 'work/visits.csv';

-- Step 5: the same for each day, and the worst three days
SELECT day, round(avg(ms)) AS average_ms, quantile_disc(ms, 0.50) AS half, quantile_disc(ms, 0.99) AS of_100_99
FROM 'work/visits.csv'
GROUP BY day
ORDER BY of_100_99 DESC
LIMIT 3;

-- Step 6: a page that asks five times
WITH ordinary AS (
    SELECT visit, ms FROM 'work/visits.csv' WHERE day < '2026-03-31'
), slow AS (
    SELECT quantile_disc(ms, 0.99) AS of_100_99 FROM ordinary
), pages AS (
    SELECT (visit - 1) // 5 AS page, max(ms) AS slowest_ask FROM ordinary GROUP BY page
)
SELECT any_value(of_100_99) AS of_100_99, count(*) AS pages,
       count(*) FILTER (WHERE slowest_ask > of_100_99) AS slower_than_that
FROM pages CROSS JOIN slow;

-- Step 7: more and more asks for one page
SELECT asks, round(100 * (1 - 0.99 ** asks), 1) AS slow_pages_in_100
FROM (VALUES (1), (5), (20), (50), (100)) AS pages(asks);

-- Step 8: 31 March, hour by hour
SELECT hour(clock) AS from_hour, count(*) AS visits, quantile_disc(ms, 0.99) AS of_100_99,
       count(*) FILTER (WHERE ms <= 1000) AS within_a_second
FROM 'work/visits.csv'
WHERE day = '2026-03-31'
GROUP BY from_hour
ORDER BY from_hour;

-- Step 9: put the hours together again, in two ways
WITH hours AS (
    SELECT hour(clock) AS from_hour, count(*) AS visits, quantile_disc(ms, 0.99) AS of_100_99,
           count(*) FILTER (WHERE ms <= 1000) AS within_a_second
    FROM 'work/visits.csv' WHERE day = '2026-03-31' GROUP BY from_hour
)
SELECT round(avg(of_100_99)) AS average_of_the_hours,
       (SELECT quantile_disc(ms, 0.99) FROM 'work/visits.csv' WHERE day = '2026-03-31') AS the_whole_day,
       round(100.0 * sum(within_a_second) / sum(visits), 1) AS in_100_within_a_second
FROM hours;

-- Step 10: the promise, over the month
SELECT round(100.0 * count(*) FILTER (WHERE ms <= 1000) / count(*), 2) AS in_100, in_100 >= 99 AS kept
FROM 'work/visits.csv';

-- Step 11: the promise, day by day
SELECT day, round(100.0 * count(*) FILTER (WHERE ms <= 1000) / count(*), 1) AS in_100, in_100 >= 99 AS kept
FROM 'work/visits.csv'
GROUP BY day
ORDER BY in_100, day
LIMIT 3;
