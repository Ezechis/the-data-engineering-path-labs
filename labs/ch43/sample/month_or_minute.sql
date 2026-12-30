-- The same computer, by the month or by the minute. Both prices are invented. March has 744 hours.
WITH work(what, hours) AS (
    VALUES ('the evening, 25 minutes', 22 * 25 / 60.0), ('reports, from nine to five', 22 * 8.0), ('a shop that never closes', 744.0)
)
SELECT what, printf('%.0f', hours) AS hours, printf('%.2f', 744 * 0.25) AS by_the_month, printf('%.2f', hours * 0.60) AS by_the_minute,
       CASE WHEN hours * 0.60 < 744 * 0.25 THEN 'by the minute' ELSE 'by the month' END AS cheaper
FROM work ORDER BY hours;
