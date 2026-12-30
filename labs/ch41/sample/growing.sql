-- How long do the two long steps take, on average, and when is the page there? Week by week, without 11 February.
SELECT CAST(date_trunc('week', evening) AS DATE) AS week_of,
       round(avg(epoch(ended_at - began_at)) FILTER (WHERE step = 'exchange') / 60) AS exchange_minutes,
       round(avg(epoch(ended_at - began_at)) FILTER (WHERE step = 'tables') / 60) AS tables_minutes,
       strftime(CAST(max(ended_at) AS TIMESTAMP), '%H:%M') AS page_on_the_last_day
FROM runs WHERE evening <> '2027-02-11'
GROUP BY week_of ORDER BY week_of;
