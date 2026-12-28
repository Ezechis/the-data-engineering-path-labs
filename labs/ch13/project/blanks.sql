-- How many boxes are blank, in every column that may be blank?
SELECT 'securities' AS in_table, 'sector' AS in_column, count(*) AS all_rows, count(*) - count(sector) AS blanks
FROM securities
UNION ALL SELECT 'orders', 'limit_ngn', count(*), count(*) - count(limit_ngn) FROM orders
UNION ALL SELECT 'orders', 'channel', count(*), count(*) - count(channel) FROM orders
UNION ALL SELECT 'orders', 'note', count(*), count(*) - count(note) FROM orders;
