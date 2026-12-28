-- Step 1: how many of the partner's accounts do we find among our clients?
SELECT count(*) AS accounts, count(c.client_no) AS found
FROM read_csv('work/saved_again.csv', all_varchar = true) AS a
LEFT JOIN read_csv('data/our_clients.csv', all_varchar = true) AS c ON c.client_no = a.account_no;

-- Step 2: what does DuckDB take Monday's account numbers for, and Tuesday's?
SELECT 'Monday' AS list, typeof(account_no) AS type, min(account_no)::VARCHAR AS first FROM 'data/accounts_2026-03-02.csv' GROUP BY ALL
UNION ALL
SELECT 'Tuesday', typeof(account_no), min(account_no)::VARCHAR FROM 'data/accounts_2026-03-03.csv' GROUP BY ALL;

-- Step 3: the checked copy, with its types
SELECT * FROM 'work/accounts.parquet' LIMIT 3;

-- Step 4: the same 200,000 rows in four formats
SELECT parse_filename(filename) AS file, round(size / 1000000, 1) AS megabytes
FROM read_blob('big/prices.*')
ORDER BY size DESC;

-- Step 5: how much room does each column take?
SELECT path_in_schema AS "column", round(sum(total_compressed_size) / 1000) AS kilobytes
FROM parquet_metadata('big/prices.parquet')
GROUP BY path_in_schema
ORDER BY kilobytes DESC;

-- Step 6: what the file knows about each block of rows
SELECT row_group_id AS block, row_group_num_rows AS "rows", stats_min_value AS first_day, stats_max_value AS last_day
FROM parquet_metadata('big/prices.parquet')
WHERE path_in_schema = 'day'
ORDER BY block;

-- Step 7: the highest price, on Monday and Tuesday
SELECT max(close) AS highest FROM read_csv(['data/prices/2026-03-02.csv', 'data/prices/2026-03-03.csv']);

-- Step 8: the highest price, with Wednesday
SELECT max(close) AS highest
FROM read_csv(['data/prices/2026-03-02.csv', 'data/prices/2026-03-03.csv', 'data/prices/2026-03-04.csv']);

-- Step 9: what has become of the columns?
DESCRIBE FROM read_csv(['data/prices/2026-03-02.csv', 'data/prices/2026-03-03.csv', 'data/prices/2026-03-04.csv']);

-- Step 10: the highest price, from the copies that were let in
SELECT max(close) AS highest, count(*) AS lines, count(close) AS prices, count(board) AS boards FROM 'work/prices/*.parquet';

-- Step 11: are the rows the same, whatever the format?
SELECT (SELECT count(*) FROM 'big/prices.csv') AS in_csv,
       (SELECT count(*) FROM 'big/prices.parquet') AS in_parquet,
       (SELECT count(*) FROM (
            SELECT * FROM 'big/prices.parquet'
            EXCEPT ALL
            SELECT day, symbol, CAST(close AS DECIMAL(12,2)), volume FROM 'big/prices.csv'
       )) AS only_in_parquet;
