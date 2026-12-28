-- Step 1: a CSV file that ends too early
SELECT count(*) AS lines FROM 'work/cut.csv';

-- Step 2: a Parquet file that ends too early
SELECT count(*) AS lines FROM 'work/cut.parquet';
