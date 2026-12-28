-- The questions of Chapter 13, in the order you need them.
-- Copy one step at a time to DuckDB's prompt, or type it.

-- Step 1: how many orders are there?
SELECT count(*) AS orders FROM orders;

-- Step 2: the first half of the report
SELECT count(*) AS financial
FROM orders AS o
JOIN securities AS s ON s.symbol = o.symbol
WHERE s.sector = 'Financial services';

-- Step 3: the second half of the report
SELECT count(*) AS other
FROM orders AS o
JOIN securities AS s ON s.symbol = o.symbol
WHERE s.sector <> 'Financial services';

-- Step 4: what does the condition say about each company?
SELECT symbol, sector, sector <> 'Financial services' AS is_other
FROM securities
ORDER BY symbol;

-- Step 5: the orders in neither half
SELECT o.order_id, o.client_no, o.symbol, o.quantity
FROM orders AS o
JOIN securities AS s ON s.symbol = o.symbol
WHERE s.sector IS NULL
ORDER BY o.order_id;

-- Step 6: large orders for two companies, without brackets
SELECT order_id, symbol, quantity
FROM orders
WHERE symbol = 'DELTAFOODS' OR symbol = 'CHIBANK' AND quantity >= 5000
ORDER BY order_id;

-- Step 7: the same, with brackets
SELECT order_id, symbol, quantity
FROM orders
WHERE (symbol = 'DELTAFOODS' OR symbol = 'CHIBANK') AND quantity >= 5000
ORDER BY order_id;

-- Step 8: a limit above 60 naira
SELECT count(*) AS above_60 FROM orders WHERE limit_ngn > 60;

-- Step 9: a limit that is not above 60 naira
SELECT count(*) AS not_above_60 FROM orders WHERE NOT (limit_ngn > 60);

-- Step 10: no limit at all
SELECT count(*) AS no_limit FROM orders WHERE limit_ngn IS NULL;

-- Step 11: a list
SELECT order_id, symbol, quantity
FROM orders
WHERE symbol IN ('BETAOIL', 'GREENAGRO')
ORDER BY order_id;

-- Step 12: a range
SELECT order_id, quantity
FROM orders
WHERE quantity BETWEEN 1000 AND 2000
ORDER BY quantity, order_id;

-- Step 13: a pattern
SELECT order_id, note FROM orders WHERE note LIKE 'Ring back%' ORDER BY order_id;

-- Step 14: a pattern anywhere in the text, in small letters or capitals
SELECT order_id, note FROM orders WHERE note ILIKE '%ring back%' ORDER BY order_id;

-- Step 15: one blank for one character
SELECT count(*) AS orders FROM orders WHERE order_id LIKE 'O-50_';

-- Step 16: how many boxes are filled in?
SELECT count(*) AS orders, count(limit_ngn) AS limits, count(channel) AS channels, count(note) AS notes
FROM orders;

-- Step 17: something to show in place of a blank
SELECT order_id, coalesce(channel, 'not recorded') AS channel
FROM orders
WHERE symbol = 'CHIBANK'
ORDER BY order_id;

-- Step 18: zero in place of a blank
SELECT order_id, quantity, limit_ngn, coalesce(limit_ngn, 0) AS pays_up_to
FROM orders
WHERE symbol = 'BETAOIL' AND side = 'BUY'
ORDER BY pays_up_to;

-- Step 19: a mark that means "nothing here" becomes a blank
SELECT nullif('n/a', 'n/a') AS first_box, nullif('APP', 'n/a') AS second_box;

-- Step 20: a group for every company
SELECT symbol, sector,
       CASE WHEN sector = 'Financial services' THEN 'Financial'
            WHEN sector IS NULL THEN 'Not decided yet'
            ELSE 'Other'
       END AS kind
FROM securities
ORDER BY symbol;

-- Step 21: the report again, with a line for every order
SELECT CASE WHEN s.sector = 'Financial services' THEN 'Financial'
            WHEN s.sector IS NULL THEN 'Not decided yet'
            ELSE 'Other'
       END AS kind,
       o.order_id, o.symbol
FROM orders AS o
JOIN securities AS s ON s.symbol = o.symbol
ORDER BY kind, o.order_id;

-- Step 22: different from, blanks included
SELECT count(*) AS not_financial
FROM orders AS o
JOIN securities AS s ON s.symbol = o.symbol
WHERE s.sector IS DISTINCT FROM 'Financial services';

-- Step 23: not in a list
SELECT symbol, sector
FROM securities
WHERE sector NOT IN ('Oil and gas', 'Consumer goods')
ORDER BY symbol;

-- Step 24: not in a list with a blank in it
SELECT symbol, sector
FROM securities
WHERE sector NOT IN ('Oil and gas', NULL)
ORDER BY symbol;

-- Step 25: a blank and a rule
SELECT NULL > 0 AS is_above_zero, NOT (NULL > 0) AS is_not_above_zero;

-- Step 26: every pair of answers
SELECT a, b, a AND b AS a_and_b, a OR b AS a_or_b
FROM (VALUES (true), (false), (NULL)) AS x (a),
     (VALUES (true), (false), (NULL)) AS y (b)
ORDER BY a DESC NULLS LAST, b DESC NULLS LAST;
