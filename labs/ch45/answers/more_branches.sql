-- In June there are six branches and not four. The evening and the reports read half as much again, and the evening's computer runs half as long again.
SET VARIABLE naira = 1390;
WITH asked AS (
    SELECT 1.5 * sum(gigabytes) FILTER (who = 'evening') AS evening,
           1.5 * sum(gigabytes) FILTER (who IN ('evening', 'reports')) + sum(gigabytes) FILTER (who NOT IN ('evening', 'reports')) AS all_together
    FROM 'in/april.csv' WHERE NOT (who = 'the wall' AND gigabytes > 1)
), june AS (
    SELECT (5.46 * 1.5 + 4.40) * getvariable('naira')
         + evening / all_together * (30.40 + (all_together - 1024) / 1024 * 6.25) * getvariable('naira')
         + 88800 AS naira
    FROM asked
)
SELECT branches, format('{:,.0f}', one_evening::DOUBLE) AS one_evening, format('{:,.0f}', (one_evening / branches)::DOUBLE) AS for_each_branch
FROM (VALUES (4, 113659 / 22.0), (6, (SELECT naira / 22 FROM june))) AS evening(branches, one_evening);
