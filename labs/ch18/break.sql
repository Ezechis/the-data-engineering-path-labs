-- Break it on purpose, Chapter 18.

-- Step 1: change something, and leave without COMMIT
BEGIN;
UPDATE clients SET city = 'Jos' WHERE client_no = '0087201';
SELECT city FROM clients WHERE client_no = '0087201';
.quit

-- Step 2: the next morning
SELECT city FROM clients WHERE client_no = '0087201';

-- Step 3: pay the 49,000 naira, and pay it again, because nobody was sure
UPDATE cash SET balance_ngn = balance_ngn + 49000 WHERE client_no = '0004127';
UPDATE cash SET balance_ngn = balance_ngn + 49000 WHERE client_no = '0004127';
SELECT balance_ngn FROM cash WHERE client_no = '0004127';

-- Step 4: two rates for the same day, in one go
INSERT INTO fx_rate VALUES
    ('2026-01-30', 'US DOLLAR', 1435.50, 1436.00, 1436.50),
    ('2026-01-30', 'US DOLLAR', 1439.50, 1440.00, 1440.50)
ON CONFLICT (rate_date, currency) DO UPDATE
SET buying = excluded.buying, central = excluded.central, selling = excluded.selling;
SELECT central FROM fx_rate WHERE rate_date = '2026-01-30' AND currency = 'US DOLLAR';
