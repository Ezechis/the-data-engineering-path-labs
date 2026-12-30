-- What lies there, and what counts?
.read open.sql
SELECT (SELECT count(*) FROM glob('files/**/*.parquet')) AS papers_that_lie_there,
       (SELECT count(*) FROM ducklake_list_files('firm', 'trades')) AS papers_that_count,
       (SELECT count(*) FROM trades) AS trades;
