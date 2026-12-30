-- The trades of each day, all together, and then by branch.
SELECT CAST(arrived_at AS DATE) AS day, count(*) AS trades,
       count(*) FILTER (WHERE branch = 'LAG') AS lagos, count(*) FILTER (WHERE branch = 'ABJ') AS abuja,
       count(*) FILTER (WHERE branch = 'KAN') AS kano,  count(*) FILTER (WHERE branch = 'ONI') AS onitsha
FROM lines
WHERE arrived_at BETWEEN '2027-02-01' AND '2027-02-13'
GROUP BY day ORDER BY day;
