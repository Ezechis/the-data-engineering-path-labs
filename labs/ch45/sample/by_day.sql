-- On which day did it begin?
SELECT strftime(moment, '%A, %d %B') AS on_day, count(*) AS questions, format('{:,.0f}', sum(gigabytes)) AS gigabytes,
       format('{:.2f}', sum(gigabytes) / 1024 * 6.25) AS dollars, repeat('#', (sum(gigabytes) / 1024 * 6.25 / 5)::INTEGER) AS each_is_5_dollars
FROM 'in/april.csv'
WHERE moment >= '2027-04-19' AND moment < '2027-04-28'
GROUP BY on_day, moment::DATE ORDER BY moment::DATE;
