-- Lab 5: the chapter's queries, in order.
-- Steps 1 and 2 need no table. Run setup.sql before step 3.

-- Step 1: a first answer
SELECT 2 + 3;

-- Step 2: a piece of text, with a heading
SELECT 'Hello, Adaeze' AS greeting;

-- Step 3: did all the rows arrive?
SELECT count(*) AS how_many FROM trades;

-- Step 4: every column, five rows
SELECT *
FROM trades
ORDER BY trade_id
LIMIT 5;

-- Step 5: choose the columns you need
SELECT trade_id, trade_date, symbol, quantity
FROM trades
ORDER BY trade_id
LIMIT 5;

-- Step 6: choose a different two
SELECT client_no, trade_id FROM trades ORDER BY trade_id LIMIT 3;

-- Step 7: keep the DELTAFOODS trades
SELECT trade_id, client_no, side, quantity
FROM trades
WHERE symbol = 'DELTAFOODS'
ORDER BY trade_id;

-- Step 8: of those, keep the purchases
SELECT trade_id, quantity
FROM trades
WHERE symbol = 'DELTAFOODS' AND side = 'BUY'
ORDER BY trade_id;

-- Step 9: the head of trading's whole question
SELECT trade_id, trade_date, client_no, quantity, price_ngn
FROM trades
WHERE symbol = 'DELTAFOODS'
  AND side = 'BUY'
  AND quantity >= 5000
ORDER BY quantity DESC, trade_id;

-- Step 10: the three largest trades in the table
SELECT trade_id, symbol, quantity
FROM trades
ORDER BY quantity DESC, trade_id
LIMIT 3;

-- Step 11: which shares were traded?
SELECT DISTINCT symbol FROM trades ORDER BY symbol;

-- Step 12: which clients should she call?
SELECT DISTINCT client_no
FROM trades
WHERE symbol = 'DELTAFOODS'
  AND side = 'BUY'
  AND quantity >= 5000
ORDER BY client_no;

-- Step 13: an error on purpose: a misspelt column
SELECT symbl FROM trades ORDER BY trade_id LIMIT 2;

-- Step 14: the same question, corrected
SELECT symbol FROM trades ORDER BY trade_id LIMIT 2;

-- Step 15: an error on purpose: text without quotes
SELECT trade_id FROM trades WHERE symbol = DELTAFOODS;

-- Step 16: no error, and no rows
SELECT trade_id FROM trades
WHERE symbol = 'deltafoods' ORDER BY trade_id;

-- Step 17: "more than" in place of "at least"
SELECT trade_id, client_no, quantity
FROM trades
WHERE symbol = 'DELTAFOODS'
  AND side = 'BUY' AND quantity > 5000
ORDER BY quantity DESC, trade_id;

-- Step 18: the people to call, with the same slip
SELECT DISTINCT client_no FROM trades
WHERE symbol = 'DELTAFOODS'
  AND side = 'BUY' AND quantity > 5000
ORDER BY client_no;

-- Step 19 (second reading): say which dates you mean
SELECT trade_id, trade_date, client_no, quantity
FROM trades
WHERE trade_date >= DATE '2026-01-01'
  AND trade_date < DATE '2026-02-01'
  AND symbol = 'DELTAFOODS'
  AND side = 'BUY'
  AND quantity >= 5000
ORDER BY quantity DESC, trade_id;

-- Step 20 (second reading): one client's trades
SELECT trade_id, symbol FROM trades
WHERE client_no = '0004127' ORDER BY trade_id;

-- Step 21 (second reading): the same, without the quotes
SELECT trade_id, symbol FROM trades
WHERE client_no = 0004127 ORDER BY trade_id;

-- Step 22 (second reading): what did DuckDB compare?
SELECT '0004127' = 4127 AS same_number,
       '0004127' = '4127' AS same_text;
