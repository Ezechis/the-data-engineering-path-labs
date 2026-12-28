-- The questions of Chapter 15, in the order you need them.
-- Copy one step at a time to DuckDB's prompt, or type it.

-- Step 1: every purchase of Delta Foods in January
SELECT trade_id, quantity, price_ngn, quantity * price_ngn AS paid
FROM trades
WHERE symbol = 'DELTAFOODS' AND side = 'BUY'
ORDER BY trade_id;

-- Step 2: two averages of the same purchases
SELECT CAST(avg(price_ngn) AS DECIMAL(10,2)) AS average_of_prices,
       CAST(sum(quantity * price_ngn) / sum(quantity) AS DECIMAL(10,2)) AS paid_for_one_share
FROM trades
WHERE symbol = 'DELTAFOODS' AND side = 'BUY';

-- Step 3: the money and the shares
SELECT sum(quantity * price_ngn) AS paid, sum(quantity) AS shares
FROM trades
WHERE symbol = 'DELTAFOODS' AND side = 'BUY';

-- Step 4: one line for the whole table
SELECT count(*) AS trades, sum(quantity) AS shares,
       min(trade_date) AS first_day, max(trade_date) AS last_day,
       max(quantity) AS largest
FROM trades;

-- Step 5: an average, before it is rounded
SELECT avg(price_ngn) AS average_of_prices
FROM trades
WHERE symbol = 'DELTAFOODS' AND side = 'BUY';

-- Step 6: the average of a column with blanks in it
SELECT count(*) AS orders, count(limit_ngn) AS with_a_limit,
       CAST(avg(limit_ngn) AS DECIMAL(10,2)) AS average_limit,
       CAST(sum(limit_ngn) / count(*) AS DECIMAL(10,2)) AS divided_by_all
FROM orders;

-- Step 7: the sum of nothing
SELECT count(*) AS trades, sum(quantity) AS shares
FROM trades
WHERE client_no = '0060214';

-- Step 8: one line for each company
SELECT symbol, count(*) AS trades, sum(quantity) AS shares, sum(quantity * price_ngn) AS naira
FROM trades
GROUP BY symbol
ORDER BY symbol;

-- Step 9: a column that is not the same for the whole group
SELECT symbol, trade_date, sum(quantity) AS shares
FROM trades
GROUP BY symbol;

-- Step 10: one line for each pair of company and side
SELECT symbol, side, count(*) AS trades, sum(quantity) AS shares
FROM trades
GROUP BY symbol, side
ORDER BY symbol, side;

-- Step 11: only the purchases go into the groups
SELECT symbol, count(*) AS purchases, sum(quantity) AS shares
FROM trades
WHERE side = 'BUY'
GROUP BY symbol
ORDER BY symbol;

-- Step 12: which companies had at least five trades? The wrong word
SELECT symbol, count(*) AS trades
FROM trades
WHERE count(*) >= 5
GROUP BY symbol;

-- Step 13: which companies had at least five trades?
SELECT symbol, count(*) AS trades
FROM trades
GROUP BY symbol
HAVING count(*) >= 5
ORDER BY trades DESC;

-- Step 14: how large is a trade, for each company?
SELECT symbol, count(*) AS trades,
       CAST(avg(quantity * price_ngn) AS DECIMAL(12,2)) AS average_trade
FROM trades
GROUP BY symbol
ORDER BY symbol;

-- Step 15: the average trade, and the average of the four averages
SELECT CAST(avg(quantity * price_ngn) AS DECIMAL(12,2)) AS average_trade,
       (SELECT CAST(avg(a) AS DECIMAL(12,2))
        FROM (SELECT avg(quantity * price_ngn) AS a FROM trades GROUP BY symbol)) AS average_of_averages
FROM trades;

-- Step 16: each day's trades, in dollars
SELECT t.trade_date, count(*) AS trades,
       sum(t.quantity * t.price_ngn) AS naira,
       CAST(sum(t.quantity * t.price_ngn / r.central) AS DECIMAL(12,2)) AS dollars
FROM trades AS t
LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR'
GROUP BY t.trade_date
ORDER BY t.trade_date;

-- Step 17: the whole month, in dollars
SELECT CAST(sum(t.quantity * t.price_ngn / r.central) AS DECIMAL(12,2)) AS dollars
FROM trades AS t
LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR';

-- Step 18: the whole month, and what is not in it
SELECT CAST(sum(t.quantity * t.price_ngn / r.central) AS DECIMAL(12,2)) AS dollars,
       count(*) AS trades,
       count(*) - count(r.central) AS without_a_rate
FROM trades AS t
LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR';

-- Step 19: how many trades did each client make? Two ways to count
SELECT c.client_no, c.name, count(*) AS lines, count(t.trade_id) AS trades
FROM clients AS c
LEFT JOIN trades AS t ON t.client_no = c.client_no
GROUP BY c.client_no, c.name
ORDER BY c.client_no;

-- Step 20: every company, traded or not
SELECT s.symbol, count(t.trade_id) AS trades, coalesce(sum(t.quantity), 0) AS shares
FROM securities AS s
LEFT JOIN trades AS t ON t.symbol = s.symbol
GROUP BY s.symbol
ORDER BY s.symbol;

-- Step 21: purchases and sales beside each other
SELECT symbol,
       sum(quantity) FILTER (WHERE side = 'BUY') AS bought,
       sum(quantity) FILTER (WHERE side = 'SELL') AS sold,
       sum(quantity) AS together
FROM trades
GROUP BY symbol
ORDER BY symbol;

-- Step 22: two trades of 500 naira each, and a report that has one of them twice
WITH ours(trade_id, naira) AS (VALUES ('A', 500), ('B', 500)),
     report(trade_id, naira) AS (VALUES ('A', 500), ('A', 500))
SELECT 'ours' AS list, count(*) AS lines, sum(naira) AS naira, count(DISTINCT trade_id) AS different_trades FROM ours
UNION ALL
SELECT 'report', count(*), sum(naira), count(DISTINCT trade_id) FROM report;

-- Step 23: compare the trade numbers themselves, in both directions, and look for repeats
WITH ours(trade_id, naira) AS (VALUES ('A', 500), ('B', 500)),
     report(trade_id, naira) AS (VALUES ('A', 500), ('A', 500))
SELECT 'missing' AS what, trade_id FROM (SELECT trade_id FROM ours EXCEPT SELECT trade_id FROM report)
UNION ALL
SELECT 'not ours', trade_id FROM (SELECT trade_id FROM report EXCEPT SELECT trade_id FROM ours)
UNION ALL
SELECT 'more than once', trade_id FROM report GROUP BY trade_id HAVING count(*) > 1;

-- Step 24: the groups, and a line for the whole
SELECT symbol, sum(quantity) AS shares
FROM trades
GROUP BY ROLLUP (symbol)
ORDER BY symbol NULLS LAST;

-- Step 25: round each trade and add, or add and then round
SELECT sum(CAST(t.quantity * t.price_ngn / r.central AS DECIMAL(12,2))) AS rounded_first,
       CAST(sum(t.quantity * t.price_ngn / r.central) AS DECIMAL(12,2)) AS rounded_last
FROM trades AS t
JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR';
