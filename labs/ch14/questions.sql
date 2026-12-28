-- The questions of Chapter 14, in the order you need them.
-- Copy one step at a time to DuckDB's prompt, or type it.

-- Step 1: how many trades, and what were they worth?
SELECT count(*) AS lines, sum(quantity * price_ngn) AS naira FROM trades;

-- Step 2: the same, on the list for the e-mails
SELECT count(*) AS lines, sum(t.quantity * t.price_ngn) AS naira
FROM trades AS t
JOIN client_emails AS e ON e.client_no = t.client_no;

-- Step 3: the first five trades
SELECT trade_id, client_no, symbol, quantity
FROM trades
WHERE trade_date <= '2026-01-15'
ORDER BY trade_id;

-- Step 4: the first five trades, on the list for the e-mails
SELECT t.trade_id, t.client_no, t.quantity, e.email
FROM trades AS t
JOIN client_emails AS e ON e.client_no = t.client_no
WHERE t.trade_date <= '2026-01-15'
ORDER BY t.trade_id, e.email;

-- Step 5: every address
SELECT client_no, email FROM client_emails ORDER BY client_no, email;

-- Step 6: each client beside each of their addresses
SELECT c.client_no, c.name, e.email
FROM clients AS c
JOIN client_emails AS e ON e.client_no = c.client_no
ORDER BY c.client_no, e.email;

-- Step 7: every client, with an address or without
SELECT c.client_no, c.name, e.email
FROM clients AS c
LEFT JOIN client_emails AS e ON e.client_no = c.client_no
ORDER BY c.client_no, e.email;

-- Step 8: every trade, with an address or without
SELECT count(*) AS lines
FROM trades AS t
LEFT JOIN client_emails AS e ON e.client_no = t.client_no;

-- Step 9: which clients have not traded?
SELECT c.client_no, c.name
FROM clients AS c
LEFT JOIN trades AS t ON t.client_no = c.client_no
WHERE t.trade_id IS NULL
ORDER BY c.client_no;

-- Step 10: the same question, asked with NOT EXISTS
SELECT c.client_no, c.name
FROM clients AS c
WHERE NOT EXISTS (SELECT 1 FROM trades AS t WHERE t.client_no = c.client_no)
ORDER BY c.client_no;

-- Step 11: how long is the exchange's list?
SELECT count(*) AS their_lines FROM their_trades;

-- Step 12: which of our trades are missing from it? Asked with NOT IN
SELECT trade_id, trade_date, symbol, side, quantity
FROM trades
WHERE trade_id NOT IN (SELECT our_ref FROM their_trades);

-- Step 13: the same question, asked with NOT EXISTS
SELECT t.trade_id, t.trade_date, t.symbol, t.side, t.quantity
FROM trades AS t
WHERE NOT EXISTS (SELECT 1 FROM their_trades AS x WHERE x.our_ref = t.trade_id);

-- Step 14: the line that spoiled the NOT IN
SELECT exchange_ref, our_ref, trade_date, symbol, side, quantity
FROM their_trades
WHERE our_ref IS NULL;

-- Step 15: every client, and what they did with CHIBANK. The condition is in WHERE
SELECT c.client_no, c.name, t.trade_id, t.side
FROM clients AS c
LEFT JOIN trades AS t ON t.client_no = c.client_no
WHERE t.symbol = 'CHIBANK'
ORDER BY c.client_no, t.trade_id;

-- Step 16: the same, with the condition in ON
SELECT c.client_no, c.name, t.trade_id, t.side
FROM clients AS c
LEFT JOIN trades AS t ON t.client_no = c.client_no AND t.symbol = 'CHIBANK'
ORDER BY c.client_no, t.trade_id;

-- Step 17: the rates of one day
SELECT rate_date, currency, central FROM fx_rate WHERE rate_date = '2026-01-22' ORDER BY currency;

-- Step 18: trades and rates, joined on the day alone
SELECT count(*) AS lines
FROM trades AS t
JOIN fx_rate AS r ON r.rate_date = t.trade_date;

-- Step 19: joined on the day and the currency
SELECT count(*) AS lines
FROM trades AS t
JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR';

-- Step 20: every trade beside its rate, for three days
SELECT t.trade_id, t.trade_date,
       CAST(t.quantity * t.price_ngn AS DECIMAL(12,2)) AS naira,
       r.central AS naira_per_dollar,
       CAST(t.quantity * t.price_ngn / r.central AS DECIMAL(12,2)) AS dollars
FROM trades AS t
LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR'
WHERE t.trade_date BETWEEN '2026-01-19' AND '2026-01-21'
ORDER BY t.trade_id;

-- Step 21: on which days did the firm trade, and no rate was published?
SELECT DISTINCT t.trade_date
FROM trades AS t
WHERE NOT EXISTS (
    SELECT 1 FROM fx_rate AS r
    WHERE r.rate_date = t.trade_date AND r.currency = 'US DOLLAR'
)
ORDER BY t.trade_date;

-- Step 22: what one client asked for, and what was done
SELECT CAST(placed_at AS DATE) AS day, 'order' AS what, symbol, side, quantity
FROM orders WHERE client_no = '0004127'
UNION ALL
SELECT trade_date, 'trade', symbol, side, quantity
FROM trades WHERE client_no = '0004127'
ORDER BY day, what;

-- Step 23: every company on either list, once
SELECT symbol FROM orders
UNION
SELECT symbol FROM trades
ORDER BY symbol;

-- Step 24: companies that were asked for and not traded
SELECT symbol FROM orders
EXCEPT
SELECT symbol FROM trades;

-- Step 25: two lists that should agree
SELECT coalesce(t.trade_id, x.exchange_ref) AS line,
       t.quantity AS ours, x.quantity AS theirs,
       CASE WHEN x.exchange_ref IS NULL THEN 'they do not have it'
            WHEN t.trade_id IS NULL THEN 'we do not have it'
            ELSE 'different quantity'
       END AS trouble
FROM trades AS t
FULL JOIN their_trades AS x ON x.our_ref = t.trade_id
WHERE t.trade_id IS NULL
   OR x.exchange_ref IS NULL
   OR t.quantity <> x.quantity
ORDER BY line;

-- Step 26: clients who share a name
SELECT a.client_no AS one, b.client_no AS other, a.name
FROM clients AS a
JOIN clients AS b ON b.name = a.name AND a.client_no < b.client_no;
