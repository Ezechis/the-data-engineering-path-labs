-- How many terabytes a month make which way the cheapest?
-- By running: at least the 62 dollars of April. The smallest size reads 1.7 terabytes in an hour (invented), and an hour costs 2 dollars.
WITH ways AS (
    SELECT terabytes, greatest(terabytes - 1, 0) * 6.25 AS grid, greatest(62, terabytes / 1.7 * 2) AS generator, 2880.0 AS contract
    FROM (VALUES (1), (3), (10), (12), (100), (1000), (3000)) AS month(terabytes)
)
SELECT terabytes, format('{:,.0f}', grid) AS by_reading, format('{:,.0f}', generator) AS by_running, format('{:,.0f}', contract) AS by_contract,
       CASE least(grid, generator, contract) WHEN grid THEN 'the grid' WHEN generator THEN 'the generator' ELSE 'the contract' END AS cheapest
FROM ways ORDER BY terabytes;
