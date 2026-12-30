-- The same in a folder without a register: from tomorrow on, the files have the better name.
.mode trash
COPY (SELECT * REPLACE (DATE '2027-04-15' AS day) RENAME (naira AS naira_paid) FROM 'folder/2027-04-14.parquet') TO 'folder/2027-04-15.parquet';
.mode duckbox
SELECT day, count(*) AS trades, count(naira) AS naira, count(naira_paid) AS naira_paid
FROM read_parquet('folder/2027-04-1[45].parquet', union_by_name => true)
GROUP BY day ORDER BY day;
