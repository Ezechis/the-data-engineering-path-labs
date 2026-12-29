-- Step 1: Which days have news since their page was made?
WITH made AS (
    SELECT day, max(done_at) AS made_at FROM runs GROUP BY day
)
SELECT m.day, m.made_at, max(t.changed_at) AS newest_stamp, string_agg(t.trade_id, ', ' ORDER BY t.trade_id) AS trades
FROM office.trades AS t
JOIN made AS m ON m.day = t.trade_date AND t.changed_at > m.made_at
GROUP BY ALL
ORDER BY m.day;
-- Step 2: How many days late did a trade come?
SELECT CAST(changed_at AS DATE) - trade_date AS days_late, count(*) AS trades
FROM office.trades
WHERE trade_date >= '2027-01-04'
GROUP BY ALL
ORDER BY days_late;
