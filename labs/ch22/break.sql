-- "Break it on purpose", Chapter 22.

-- Step 1: order by a number, and then add a column
SELECT symbol, sum(quantity) AS shares FROM trades GROUP BY symbol ORDER BY 2 DESC;
SELECT t.symbol, s.company, sum(t.quantity) AS shares
FROM trades AS t JOIN securities AS s ON s.symbol = t.symbol
GROUP BY t.symbol, s.company ORDER BY 2 DESC;

-- Step 2: take every column, whatever there is
CREATE TABLE addresses_sent AS SELECT * FROM client_emails;
ALTER TABLE client_emails ADD COLUMN bounced BOOLEAN;
INSERT INTO addresses_sent SELECT * FROM client_emails;
