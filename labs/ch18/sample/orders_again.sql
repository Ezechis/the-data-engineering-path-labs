-- The orders of 26 January come again. The new list takes the place of the old one, or nothing happens.
BEGIN;
DELETE FROM orders WHERE placed_at >= '2026-01-26' AND placed_at < '2026-01-27';
INSERT INTO orders SELECT * FROM 'data/orders_26_jan_again.csv';
COMMIT;
