-- The changes of Chapter 18, in the order you need them.
-- Type them. Do not copy the whole file: some steps are there to go wrong.

-- Step 1: a client has moved to Enugu, and Enter was pressed too early
.changes on
UPDATE clients SET city = 'Enugu';
.changes off
SELECT city, count(*) AS clients FROM clients GROUP BY city;

-- Step 2: the same slip, on chalk
BEGIN;
UPDATE clients SET city = 'Enugu';
SELECT city, count(*) AS clients FROM clients GROUP BY city;
ROLLBACK;
SELECT count(DISTINCT city) AS cities FROM clients;

-- Step 3: look first, with the WHERE that you mean to use
SELECT client_no, name, city FROM clients WHERE name = 'Kola Bello';

-- Step 4: look, change, look again, and only then cut
BEGIN;
UPDATE clients SET city = 'Enugu' WHERE client_no = '0013350';
SELECT client_no, name, city FROM clients WHERE name = 'Kola Bello';
COMMIT;

-- Step 5: a new client, and the same one again
INSERT INTO clients (client_no, name, city, risk_profile) VALUES ('0091105', 'Zainab Musa', 'Kano', 2);
INSERT INTO clients (client_no, name, city, risk_profile) VALUES ('0091105', 'Zainab Musa', 'Kano', 2);

-- Step 6: a client leaves. Take the row out?
DELETE FROM clients WHERE client_no = '0047720';

-- Step 7: say it, and keep the row
ALTER TABLE clients ADD COLUMN left_on DATE;
UPDATE clients SET left_on = '2026-02-02' WHERE client_no = '0047720';
SELECT client_no, name, left_on FROM clients WHERE client_no >= '0047720' ORDER BY client_no;

-- Step 8: what Adaeze Obi has in Beta Oil, and in the account
SELECT h.quantity AS shares, c.balance_ngn
FROM holdings AS h
JOIN cash AS c ON c.client_no = h.client_no
WHERE h.client_no = '0004127' AND h.symbol = 'BETAOIL';

-- Step 9: the sale, half done
UPDATE holdings SET quantity = quantity - 500 WHERE client_no = '0004127' AND symbol = 'BETAOIL';

-- Step 10: the sale, as one thing
BEGIN;
UPDATE holdings SET quantity = quantity - 500 WHERE client_no = '0004127' AND symbol = 'BETAOIL';
UPDATE cash SET balance_ngn = balance_ngn + 49000 WHERE client_no = '0004127';
COMMIT;

-- Step 11: a sale of more than there is
BEGIN;
UPDATE cash SET balance_ngn = balance_ngn + 490000 WHERE client_no = '0004127';
UPDATE holdings SET quantity = quantity - 5000 WHERE client_no = '0004127' AND symbol = 'BETAOIL';
SELECT balance_ngn FROM cash WHERE client_no = '0004127';
ROLLBACK;
SELECT balance_ngn FROM cash WHERE client_no = '0004127';

-- Step 12: three rates come from the bank
SELECT n.rate_date, n.central AS new, r.central AS here
FROM 'data/rates_again.csv' AS n
LEFT JOIN fx_rate AS r ON r.rate_date = n.rate_date AND r.currency = n.currency
ORDER BY n.rate_date;

-- Step 13: load them as always
COPY fx_rate FROM 'data/rates_again.csv' (HEADER);

-- Step 14: leave what is there alone
INSERT INTO fx_rate SELECT * FROM 'data/rates_again.csv'
ON CONFLICT DO NOTHING;

-- Step 15: how do the three days look now?
SELECT rate_date, central FROM fx_rate
WHERE currency = 'US DOLLAR' AND rate_date IN ('2026-01-19', '2026-01-20', '2026-01-27')
ORDER BY rate_date;

-- Step 16: put the newer one in its place
INSERT INTO fx_rate SELECT * FROM 'data/rates_again.csv'
ON CONFLICT (rate_date, currency) DO UPDATE
SET buying = excluded.buying, central = excluded.central, selling = excluded.selling;

-- Step 17: the trades of 26 January, before
SELECT trade_id, client_no, symbol, side, quantity FROM trades
WHERE trade_date = '2026-01-26' ORDER BY trade_id;

-- Step 18: the whole day again, as one thing
BEGIN;
DELETE FROM trades WHERE trade_date = '2026-01-26';
INSERT INTO trades SELECT * FROM 'data/trades_26_jan_again.csv';
COMMIT;

-- Step 19: one statement that says what to do in each case
MERGE INTO fx_rate AS r
USING 'data/rates_again.csv' AS n ON r.rate_date = n.rate_date AND r.currency = n.currency
WHEN MATCHED AND r.central <> n.central THEN
    UPDATE SET buying = n.buying, central = n.central, selling = n.selling
WHEN NOT MATCHED THEN
    INSERT VALUES (n.rate_date, n.currency, n.buying, n.central, n.selling)
RETURNING merge_action, rate_date, central;
