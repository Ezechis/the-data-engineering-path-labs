-- The questions of Chapter 19, in the order you need them.
-- Copy one step at a time to DuckDB's prompt, or type it.

-- Step 1: the sheet, or as much of it as fits
SELECT line, client, city, broker, extension AS ext, symbol, quantity FROM sheet ORDER BY line;

-- Step 2: which extension does Ngozi Eze have?
SELECT extension, count(*) AS lines FROM sheet WHERE broker = 'Ngozi Eze' GROUP BY extension ORDER BY lines DESC;

-- Step 3: a new broker, who has not traded yet
BEGIN;
INSERT INTO sheet (line, broker, extension) VALUES (19, 'Tola Ajayi', '233');
SELECT count(*) AS trades FROM sheet;
ROLLBACK;

-- Step 4: Nkechi Umeh's trade was cancelled. Take the line out
BEGIN;
DELETE FROM sheet WHERE line = 10;
SELECT client, city, emails FROM sheet WHERE client = 'Nkechi Umeh';
ROLLBACK;

-- Step 5: does each broker have one extension?
SELECT broker, count(DISTINCT extension) AS extensions, string_agg(DISTINCT extension, ' ' ORDER BY extension) AS which
FROM sheet GROUP BY broker HAVING count(DISTINCT extension) > 1;

-- Step 6: does each client have one city, and one broker?
SELECT client, count(DISTINCT city) AS cities, count(DISTINCT broker) AS brokers
FROM sheet GROUP BY client ORDER BY client;

-- Step 7: who can be reached at c.okeke@example.com?
SELECT DISTINCT client FROM sheet WHERE emails = 'c.okeke@example.com';

-- Step 8: one address in each row
SELECT DISTINCT client, unnest(string_split(emails, ', ')) AS email FROM sheet ORDER BY client, email;

-- Step 9: is the amount what it should be?
SELECT line, quantity, price_ngn, amount_ngn, quantity * price_ngn AS worked_out
FROM sheet WHERE amount_ngn <> quantity * price_ngn;

-- Step 10: the people of the firm, each of them once
SELECT * FROM brokers ORDER BY broker_id;
SELECT * FROM clients ORDER BY client_no;
SELECT * FROM client_emails ORDER BY client_no, email;

-- Step 11: the two troubles again
INSERT INTO brokers VALUES (3, 'Tola Ajayi', '233');
DELETE FROM trades WHERE trade_id = 'K-0010';
SELECT name, city FROM clients WHERE name = 'Nkechi Umeh';

-- Step 12: Ngozi Eze gets another extension
.changes on
UPDATE brokers SET extension = '219' WHERE name = 'Ngozi Eze';
.changes off
SELECT DISTINCT broker, extension FROM sheet_again ORDER BY broker;

-- Step 13: which companies does each client want news of?
CREATE TABLE watchlist (
    client_no  VARCHAR  NOT NULL REFERENCES clients (client_no),
    symbol     VARCHAR  NOT NULL REFERENCES securities (symbol),
    since      DATE     NOT NULL,
    PRIMARY KEY (client_no, symbol)
);
INSERT INTO watchlist VALUES
    ('0300002', 'BETAOIL', '2026-02-02'), ('0300002', 'CHIBANK', '2026-02-02'), ('0300004', 'BETAOIL', '2026-02-03');
INSERT INTO watchlist VALUES ('0300002', 'BETAOIL', '2026-02-09');

-- Step 14: four rows that must not get in
INSERT INTO clients VALUES ('30006', 'Tari Ebi', 'Yenagoa');
INSERT INTO securities VALUES ('BETA', 'Beta Oil Plc');
INSERT INTO client_emails VALUES ('0300004', 'musa@example.org, musa2@example.org');
INSERT INTO trades VALUES ('K-0019', '2025-12-19', '0300009', 1, 'BETAOIL', 'BUY', 100, 96.50);

-- Step 15: is anything lost? The sheet, and the sheet put together again, side by side
WITH beside AS (
    SELECT s.line,
           concat_ws(', ', s.city, s.extension, s.company, s.amount_ngn) AS in_the_sheet,
           concat_ws(', ', a.city, a.extension, a.company, a.amount_ngn) AS from_the_tables
    FROM sheet AS s
    FULL JOIN sheet_again AS a ON a.line = s.line
)
SELECT * FROM beside
WHERE in_the_sheet IS DISTINCT FROM from_the_tables
ORDER BY line;

-- Step 16: let the database count
CREATE SEQUENCE next_broker START 4;
INSERT INTO brokers VALUES (nextval('next_broker'), 'Uche Nna', '234');
BEGIN;
INSERT INTO brokers VALUES (nextval('next_broker'), 'Somebody Else', '235');
ROLLBACK;
INSERT INTO brokers VALUES (nextval('next_broker'), 'Amaka Obiora', '236');
SELECT * FROM brokers ORDER BY broker_id;
