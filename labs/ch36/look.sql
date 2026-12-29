-- Step 1: How many rows has sales_lines, and how many trades?
SELECT count(*) AS rows, count(DISTINCT trade_id) AS trades FROM sales_lines;

-- Step 2: What is written beside the tables?
SELECT table_name, comment FROM duckdb_tables() WHERE comment IS NOT NULL
UNION ALL
SELECT view_name, comment FROM duckdb_views() WHERE comment IS NOT NULL
ORDER BY table_name;

-- Step 3: Which words stand for a sector that nobody has told us?
SELECT sector, count(*) AS trades
FROM sales_lines
WHERE sector LIKE 'No%'
GROUP BY sector;
