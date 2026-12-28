-- Which months of the inflation list have the same eight figures as the month before? For a person to look at.
WITH beside AS (
    SELECT month, percent,
           lag(percent) OVER (PARTITION BY basket, compared_with ORDER BY month) AS before
    FROM inflation
)
SELECT month, count(*) AS figures, min(percent) AS lowest, max(percent) AS highest
FROM beside
GROUP BY month
HAVING count(*) = count(CASE WHEN percent = before THEN 1 END)
ORDER BY month;
