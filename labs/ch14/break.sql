-- Break it on purpose, Chapter 14.

-- Step 1: how many shares changed hands?
SELECT sum(quantity) AS shares FROM trades;

-- Step 2: the same, from the list with the doubled lines, "repaired" with DISTINCT
SELECT sum(DISTINCT t.quantity) AS shares
FROM trades AS t
LEFT JOIN client_emails AS e ON e.client_no = t.client_no;

-- Step 3: how many lines should there be, if the two lists are put under each other?
SELECT (SELECT count(*) FROM orders) + (SELECT count(*) FROM trades) AS lines;

-- Step 4: put under each other with UNION
SELECT count(*) AS lines
FROM (SELECT client_no, symbol, side FROM orders
      UNION
      SELECT client_no, symbol, side FROM trades);

-- Step 5: the columns of the second question are in another order
SELECT symbol, side FROM orders WHERE order_id = 'O-501'
UNION ALL
SELECT side, symbol FROM trades WHERE trade_id = 'T-1001';
