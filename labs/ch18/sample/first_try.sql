-- A first try. Run it once with a good list, and it does what it should.
DELETE FROM orders WHERE placed_at >= '2026-01-26' AND placed_at < '2026-01-27';
INSERT INTO orders SELECT * FROM 'data/orders_26_jan_again.csv';
