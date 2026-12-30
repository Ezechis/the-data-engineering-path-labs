-- Which depot outside Nigeria has people in it, and stands in no register?
SELECT w.depot, w.country, w.holds, coalesce('since ' || l.since, 'NOBODY HAS WRITTEN IT DOWN') AS in_the_register
FROM 'where.csv' AS w LEFT JOIN 'left_the_country.csv' AS l USING (depot, country)
WHERE w.country <> 'Nigeria' AND w.holds = 'people'
ORDER BY l.since NULLS LAST;
