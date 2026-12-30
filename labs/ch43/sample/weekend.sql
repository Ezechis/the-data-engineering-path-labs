-- The landlord's page on Tuesday, 30 March, at eight in the morning.
SELECT place, what, max(how_many) AS at_once, count(*) AS hours,
       printf('%,.2f', sum(dollars)) AS dollars, printf('%,.0f', sum(dollars) * 1390) AS naira
FROM 'in/meter.csv'
GROUP BY place, what
ORDER BY sum(dollars) DESC;
