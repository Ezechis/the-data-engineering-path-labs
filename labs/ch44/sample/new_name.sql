-- "naira" gets a better name. How many papers have to be written again?
.read open.sql
SET VARIABLE lay_there = (SELECT count(*) FROM glob('files/**/*.parquet'));
ALTER TABLE trades RENAME naira TO naira_paid;
SELECT getvariable('lay_there') AS papers_before, count(*) AS papers_after FROM glob('files/**/*.parquet');
