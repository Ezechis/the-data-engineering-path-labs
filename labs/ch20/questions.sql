-- Every question of Chapter 20, in order. Type them at DuckDB's prompt in big.duckdb.

-- Step 1: how much is there?
SELECT count(*) AS trades, count(DISTINCT client_no) AS clients, min(trade_date) AS first_day, max(trade_date) AS last_day
FROM trades;

-- Step 2: the page for one client
SELECT trade_id, trade_date, symbol, quantity, price_ngn FROM trades
WHERE client_no = '0004127' ORDER BY trade_date DESC LIMIT 5;

-- Step 3: how will it be done?
EXPLAIN
SELECT sum(quantity) AS shares FROM trades WHERE client_no = '0004127';

-- Step 4: how was it done?
EXPLAIN ANALYZE
SELECT sum(quantity) AS shares FROM trades WHERE client_no = '0004127';

-- Step 5: make an index
CREATE INDEX trades_by_client ON trades (client_no);

-- Step 6: a key has an index already
EXPLAIN ANALYZE SELECT city FROM clients WHERE client_no = '0004127';

-- Step 7: an index on a column with four values
CREATE INDEX trades_by_symbol ON trades (symbol);
EXPLAIN ANALYZE SELECT sum(quantity) AS shares FROM trades WHERE symbol = 'BETAOIL';

-- Step 8: the column is hidden in a CAST
EXPLAIN ANALYZE SELECT sum(quantity) AS shares FROM trades WHERE CAST(client_no AS INTEGER) = 4127;

-- Step 9: one day, and there is no index on the day
EXPLAIN ANALYZE SELECT sum(quantity) AS shares FROM trades WHERE trade_date = DATE '2023-05-05';

-- Step 10: the same rows in another order
CREATE TABLE trades_sorted AS SELECT * FROM trades ORDER BY client_no;
EXPLAIN ANALYZE SELECT sum(quantity) AS shares FROM trades_sorted WHERE client_no = '0004127';
EXPLAIN ANALYZE SELECT sum(quantity) AS shares FROM trades_sorted WHERE trade_date = DATE '2023-05-05';
