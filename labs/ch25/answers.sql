-- Question 1: which files reached us later than the day that they are about?
SELECT source, day, "copy", arrived, arrived - day AS days_later
FROM 'raw/arrived.csv'
WHERE arrived > day
ORDER BY day, "copy";

-- Question 3: the same prices, one share after another
COPY (SELECT * FROM 'big/prices.parquet' ORDER BY symbol, day) TO 'big/by_share.parquet' (ROW_GROUP_SIZE 50000);
SELECT row_group_id AS block, min(stats_min_value) FILTER (path_in_schema = 'day') AS first_day,
       max(stats_max_value) FILTER (path_in_schema = 'day') AS last_day,
       min(stats_min_value) FILTER (path_in_schema = 'symbol') AS first_share,
       max(stats_max_value) FILTER (path_in_schema = 'symbol') AS last_share
FROM parquet_metadata('big/by_share.parquet')
GROUP BY block
ORDER BY block;
