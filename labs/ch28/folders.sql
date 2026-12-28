-- Step 1: a folder for each month
COPY (SELECT *, strftime(traded_on, '%Y-%m') AS month FROM 'work/lean.parquet')
TO 'work/by_month' (FORMAT parquet, PARTITION_BY (month), PARQUET_VERSION v2);
SELECT file_name AS file, num_rows AS "rows"
FROM parquet_file_metadata('work/by_month/*/*.parquet')
ORDER BY file;

-- Step 2: what is in the folder's name, and not in the file
SELECT trade_no, traded_on, month
FROM read_parquet('work/by_month/*/*.parquet', hive_partitioning = true)
ORDER BY trade_no DESC
LIMIT 2;

-- Step 3: the report for March
SELECT symbol, sum(quantity * price) AS traded
FROM read_parquet('work/by_month/*/*.parquet', hive_partitioning = true)
WHERE month = '2026-03'
GROUP BY symbol
ORDER BY traded DESC
LIMIT 3;
