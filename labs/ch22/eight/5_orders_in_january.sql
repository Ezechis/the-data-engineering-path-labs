-- How many orders were placed in January 2026, by the server's clock? One row, with one number.
SELECT count(*) AS orders FROM orders
WHERE placed_at BETWEEN '2026-01-01' AND '2026-01-31';
