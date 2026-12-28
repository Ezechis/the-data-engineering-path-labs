-- Lab 12, "Break it on purpose". Each mistake has a database of its own.

-- Step 1: somebody loads the register a second time
COPY clients FROM 'data/clients.csv' (HEADER);

-- Step 2: how many clients?
SELECT count(*) AS clients FROM clients;

-- Step 3: how many trades, once they are put beside their clients?
SELECT count(*) AS how_many
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no;

-- Step 4: a trade for a client who does not exist
INSERT INTO trades VALUES ('T-1025', '2026-02-02', '0099999', 'BETAOIL', 'BUY', 100, 98.20);

-- Step 5: how many trades?
SELECT count(*) AS trades FROM trades;

-- Step 6: and beside their clients?
SELECT count(*) AS how_many
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no;

-- Step 7: what became of Adaeze's number?
SELECT client_no, name FROM clients ORDER BY client_no LIMIT 3;

-- Step 8: a question that does not say how the tables fit together
SELECT count(*) AS how_many FROM trades, clients;
