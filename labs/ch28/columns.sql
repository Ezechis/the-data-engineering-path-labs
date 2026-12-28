-- Step 1: DuckDB packs the same columns
CREATE TABLE trades AS
FROM read_csv('work/trades.csv', types = {'client_no': 'VARCHAR', 'price': 'DECIMAL(10, 2)', 'quantity': 'INTEGER'});
CHECKPOINT;
SELECT column_name, string_agg(DISTINCT compression) AS packed_as
FROM pragma_storage_info('trades')
WHERE segment_type <> 'VALIDITY'
GROUP BY column_id, column_name
ORDER BY column_id;

-- Step 2: write it as Parquet, in the old way and in the new one
COPY trades TO 'work/old_way.parquet' (ROW_GROUP_SIZE 20480);
COPY trades TO 'work/trades.parquet' (ROW_GROUP_SIZE 20480, PARQUET_VERSION v2);
SELECT parse_filename(file_name) AS file, round(file_size_bytes / 1000000, 1) AS megabytes
FROM parquet_file_metadata('work/*.parquet')
ORDER BY file;

-- Step 3: how much each column takes
SELECT path_in_schema AS "column", round(sum(total_compressed_size) / 1000, 1) AS kilobytes
FROM parquet_metadata('work/trades.parquet')
GROUP BY column_id, path_in_schema
ORDER BY column_id;
