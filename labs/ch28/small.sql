-- Step 1: how much of the small files is only their list of contents?
SELECT count(*) AS files, round(avg(num_rows)) AS "rows of each", round(avg(file_size_bytes)) AS "bytes of each",
       round(avg(footer_size)) AS "list of contents"
FROM parquet_file_metadata('work/arriving/*.parquet');
