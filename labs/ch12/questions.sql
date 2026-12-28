-- Lab 12: the chapter's questions, in order. Copy one step at a time to DuckDB's prompt.

-- Step 1: fill the first table
COPY clients FROM 'data/clients.csv' (HEADER);

-- Step 2: did all the rows arrive?
SELECT count(*) AS how_many FROM clients;

-- Step 3: the whole register
SELECT * FROM clients ORDER BY client_no;

-- Step 4: one that gets through, and should not
INSERT INTO clients VALUES ('4127', 'Adaeze Obi', 'Lagso', 2);

-- Step 5: who is in the register twice?
SELECT * FROM clients WHERE name = 'Adaeze Obi' ORDER BY client_no;

-- Step 6: take it out again
DELETE FROM clients WHERE client_no = '4127';

-- Step 7: fill the other two tables
COPY securities FROM 'data/securities.csv' (HEADER);
COPY trades FROM 'data/trades.csv' (HEADER);

-- Step 8: how many of each?
SELECT count(*) AS companies FROM securities;
SELECT count(*) AS trades FROM trades;

-- Step 9: choose rows
SELECT * FROM clients WHERE city = 'Enugu' ORDER BY client_no;

-- Step 10: choose columns
SELECT name, city FROM clients ORDER BY client_no LIMIT 3;

-- Step 11: one trade
SELECT trade_id, client_no, quantity FROM trades WHERE trade_id = 'T-1014';

-- Step 12: and the client it points at
SELECT client_no, name, city FROM clients WHERE client_no = '0052216';

-- Step 13: put the two together
SELECT trades.trade_id, trades.quantity, clients.name, clients.city
FROM trades
JOIN clients ON clients.client_no = trades.client_no
WHERE trades.trade_id = 'T-1014';

-- Step 14: does every trade find its client?
SELECT count(*) AS how_many
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no;

-- Step 15: the head of trading's list
SELECT DISTINCT c.client_no, c.name, c.city
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no
WHERE t.symbol = 'DELTAFOODS'
  AND t.side = 'BUY'
  AND t.quantity >= 5000
ORDER BY c.client_no;

-- Step 16: three tables at once
SELECT t.trade_id, c.name, s.company, t.quantity
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no
JOIN securities AS s ON s.symbol = t.symbol
WHERE t.trade_date = '2026-01-22'
ORDER BY t.trade_id;

-- Step 17: where the letter went wrong
SELECT client_no, name, city FROM clients
WHERE name = 'Kola Bello' ORDER BY client_no;

-- Step 18: what the Kola Bello of Ibadan did
SELECT trade_id, trade_date, side, quantity FROM trades
WHERE client_no = '0013350' AND symbol = 'DELTAFOODS';

-- Step 19: a blank
SELECT * FROM securities ORDER BY symbol;

-- Step 20: looking for it the wrong way
SELECT symbol FROM securities WHERE sector = NULL;

-- Step 21: looking for it the right way
SELECT symbol FROM securities WHERE sector IS NULL;

-- Step 22: an answer with repeats in it
SELECT symbol FROM trades WHERE trade_date = '2026-01-29' OR trade_date = '2026-01-30'
ORDER BY symbol;

-- Step 23: how many symbols, and how many different ones?
SELECT count(symbol) AS symbols, count(DISTINCT symbol) AS different FROM trades;

-- Step 24: a price with one figure too many
SELECT CAST(12.405 AS DECIMAL(10,2)) AS price_ngn;
