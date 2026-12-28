-- Step 1: two files instead of one
COPY (SELECT * EXCLUDE (remark) FROM 'work/trades.parquet') TO 'work/lean.parquet' (ROW_GROUP_SIZE 20480, PARQUET_VERSION v2);
COPY (SELECT trade_no, remark FROM 'work/trades.parquet') TO 'work/remarks.parquet' (ROW_GROUP_SIZE 20480, PARQUET_VERSION v2);
SELECT parse_filename(file_name) AS file, num_rows AS "rows", round(file_size_bytes / 1000000, 1) AS megabytes
FROM parquet_file_metadata(['work/trades.parquet', 'work/lean.parquet', 'work/remarks.parquet']);

-- Step 2: when somebody does ask for a remark
SELECT trade_no, traded_on, symbol, remark
FROM 'work/lean.parquet'
JOIN 'work/remarks.parquet' USING (trade_no)
WHERE trade_no = 149001;

-- Step 3: does each trade have its remark, and each remark its trade?
SELECT count(*) AS together, count(symbol) AS with_a_trade, count(remark) AS with_a_remark
FROM 'work/lean.parquet'
FULL JOIN 'work/remarks.parquet' USING (trade_no);
