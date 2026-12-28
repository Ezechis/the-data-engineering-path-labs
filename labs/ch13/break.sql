-- Break it on purpose, Chapter 13.

-- Step 1: everything that is not financial is called Other
SELECT symbol,
       CASE WHEN sector = 'Financial services' THEN 'Financial' ELSE 'Other' END AS kind
FROM securities
ORDER BY symbol;

-- Step 2: no ELSE
SELECT order_id, quantity,
       CASE WHEN quantity >= 5000 THEN 'Large' WHEN quantity >= 1000 THEN 'Medium' END AS size
FROM orders
WHERE symbol = 'BETAOIL' OR symbol = 'CHIBANK'
ORDER BY order_id;

-- Step 3: the wide question first
SELECT order_id, quantity,
       CASE WHEN quantity >= 1000 THEN 'Medium' WHEN quantity >= 5000 THEN 'Large' ELSE 'Small' END AS size
FROM orders
WHERE symbol = 'DELTAFOODS'
ORDER BY order_id;

-- Step 4: looking for an empty text
SELECT count(*) AS found FROM orders WHERE channel = '';
