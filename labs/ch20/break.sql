-- "Break it on purpose", Chapter 20.

-- Step 1: an index that is also a rule
CREATE UNIQUE INDEX one_trade_a_day ON trades (client_no, trade_date);
INSERT INTO trades VALUES ('T-2000000', DATE '2025-06-16', '0004127', 'CHIBANK', 100, 57.25);
