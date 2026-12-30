-- Somebody reads the papers and does not ask the register.
.read open.sql
SELECT (SELECT count(*) FROM read_parquet('files/main/trades/*[0-9a-f].parquet', union_by_name => true)) AS trades_in_all_papers,
       (SELECT count(*) FROM trades) AS trades_in_the_table;
