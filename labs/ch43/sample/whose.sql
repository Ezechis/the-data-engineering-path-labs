-- For what was it bought? Without the forty from Oregon.
SELECT coalesce(bought_for, '(nobody knows)') AS bought_for, printf('%,.2f', sum(dollars)) AS dollars,
       printf('%.0f %%', 100 * sum(dollars) / sum(sum(dollars)) OVER ()) AS part
FROM 'in/meter.csv'
WHERE place = 'af-south-1'
GROUP BY bought_for
ORDER BY sum(dollars) DESC;
