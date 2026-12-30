-- What the first paper says about its columns, and what the register says about the seventh.
.read open.sql
SET VARIABLE first_paper = (SELECT min(file) FROM glob('files/main/trades/*.parquet'));
SELECT field_id AS number, name AS on_the_paper FROM parquet_schema(getvariable('first_paper')) WHERE field_id IS NOT NULL ORDER BY number;
SELECT column_id AS number, column_name AS in_the_register, begin_snapshot AS counts_from, end_snapshot AS until
FROM __ducklake_metadata_firm.ducklake_column WHERE column_id = 7 ORDER BY counts_from;
SELECT trade, naira_paid FROM trades WHERE day = '2027-01-04' ORDER BY trade LIMIT 2;
