-- How many deals came from each country? With DuckDB.
SELECT country, count(*) AS count, sum(quantity) AS sum
FROM 'deals.csv'
GROUP BY country
ORDER BY count DESC;
SELECT count(*) AS together FROM 'deals.csv';
