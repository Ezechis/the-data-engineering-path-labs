-- Who has asked how much, and what did it cost?
SELECT who, count(*) AS questions, format('{:,.0f}', sum(gigabytes)) AS gigabytes, format('{:.2f}', sum(gigabytes) / 1024 * 6.25) AS dollars
FROM 'in/april.csv'
GROUP BY who
ORDER BY sum(gigabytes) DESC;
