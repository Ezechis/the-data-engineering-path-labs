-- The page on the wall, before and after that Monday. One dollar is 1,390 naira.
SELECT CASE WHEN moment < TIMESTAMP '2027-04-26 10:00' THEN 'the first page' ELSE 'since Monday, 26 April' END AS the_wall,
       count(*) AS questions, format('{:,.1f}', sum(gigabytes)) AS gigabytes,
       format('{:,.0f}', sum(greatest(gigabytes, 0.01)) / 1024 * 6.25 * 1390) AS naira
FROM 'in/april.csv'
WHERE who = 'the wall'
GROUP BY the_wall ORDER BY questions DESC;
