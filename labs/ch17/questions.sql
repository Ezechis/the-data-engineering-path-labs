-- The questions of Chapter 17, in the order you need them.
-- Copy one step at a time to DuckDB's prompt, or type it.

-- Step 1: how many orders came in January? The first try
SELECT count(*) AS orders
FROM orders
WHERE placed_at BETWEEN '2026-01-01' AND '2026-01-31';

-- Step 2: the orders at the end of the month
SELECT order_id, placed_at
FROM orders
WHERE placed_at >= '2026-01-30'
ORDER BY placed_at;

-- Step 3: what is a day, when you compare it with a moment?
SELECT CAST('2026-01-31' AS TIMESTAMP) AS the_31st;

-- Step 4: how many orders came in January? From the first moment up to the next month
SELECT count(*) AS orders
FROM orders
WHERE placed_at >= '2026-01-01' AND placed_at < '2026-02-01';

-- Step 5: working with days and with moments
SELECT DATE '2026-01-30' - DATE '2026-01-12' AS days_between,
       DATE '2026-01-29' + 2 AS two_days_later,
       TIMESTAMP '2026-01-31 18:05' - TIMESTAMP '2026-01-31 09:22' AS time_between;

-- Step 6: what is one month after 31 January?
SELECT CAST(DATE '2026-01-31' + INTERVAL 1 MONTH AS DATE) AS one_month,
       CAST(DATE '2026-01-31' + INTERVAL 1 MONTH + INTERVAL 1 MONTH AS DATE) AS one_and_one,
       CAST(DATE '2026-01-31' + INTERVAL 2 MONTH AS DATE) AS two_months;

-- Step 7: the trades of each week
SELECT CAST(date_trunc('week', trade_date) AS DATE) AS week_begins,
       count(*) AS trades,
       sum(quantity * price_ngn) AS naira
FROM trades
GROUP BY week_begins
ORDER BY week_begins;

-- Step 8: the week that belongs to two years
SELECT day, dayname(day) AS name, year(day) AS year, week(day) AS week, isoyear(day) AS year_of_week
FROM (VALUES (DATE '2025-12-28'), (DATE '2025-12-29'), (DATE '2025-12-31'), (DATE '2026-01-02')) AS days (day);

-- Step 9: the server's clock, and the clock on the wall in Lagos
SELECT order_id, placed_at AS server_clock,
       placed_at AT TIME ZONE 'UTC' AT TIME ZONE 'Africa/Lagos' AS in_lagos
FROM orders
WHERE placed_at >= '2026-01-31'
ORDER BY placed_at;

-- Step 10: how many orders came in January, in Lagos?
WITH local AS (
    SELECT placed_at AT TIME ZONE 'UTC' AT TIME ZONE 'Africa/Lagos' AS in_lagos FROM orders
)
SELECT count(*) AS orders
FROM local
WHERE in_lagos >= '2026-01-01' AND in_lagos < '2026-02-01';

-- Step 11: which currencies did the Central Bank publish on three days of August 2012?
SELECT currency, count(*) AS rates
FROM old_rates
WHERE rate_date BETWEEN '2012-08-06' AND '2012-08-08'
GROUP BY currency
ORDER BY currency;

-- Step 12: make the invisible visible
SELECT id, rate_date, '[' || currency || ']' AS in_brackets, length(currency) AS letters
FROM old_rates
WHERE currency LIKE 'EURO%'
ORDER BY rate_date;

-- Step 13: take off what is at the ends, and count again
SELECT trim(currency, ' ' || chr(9)) AS currency, count(*) AS rates
FROM old_rates
WHERE rate_date BETWEEN '2012-08-06' AND '2012-08-08'
GROUP BY ALL
ORDER BY ALL;

-- Step 14: the sheet, as it was kept
SELECT * FROM old_sheet ORDER BY line;

-- Step 15: ask for dates, and get an error
SELECT line, CAST(day AS DATE) AS day FROM old_sheet;

-- Step 16: two ways to read the same text
SELECT line, day,
       CAST(try_strptime(day, '%d/%m/%Y') AS DATE) AS day_first,
       CAST(try_strptime(day, '%m/%d/%Y') AS DATE) AS month_first
FROM old_sheet
ORDER BY line;

-- Step 17: turn every box into what it should be
CREATE VIEW sheet_read AS
SELECT line,
       CAST(try_strptime(day, '%d/%m/%Y') AS DATE) AS day,
       upper(replace(symbol, ' ', '')) AS symbol,
       TRY_CAST(replace(replace(quantity, ',', ''), ' ', '') AS INTEGER) AS quantity,
       TRY_CAST(replace(price, ',', '.') AS DECIMAL(10,2)) AS price
FROM old_sheet;

SELECT * FROM sheet_read ORDER BY line;

-- Step 18: what could not be read, beside what was written there
SELECT s.line, s.day AS written_day, r.day, s.quantity AS written_quantity, r.quantity
FROM old_sheet AS s
JOIN sheet_read AS r ON r.line = s.line
WHERE r.day IS NULL OR r.quantity IS NULL OR r.price IS NULL;

-- Step 19: two ways to divide, and one way to be nearly right
SELECT 7 / 2 AS divided, 7 // 2 AS whole_times,
       0.1 + 0.2 AS exact, CAST(0.1 AS DOUBLE) + CAST(0.2 AS DOUBLE) AS nearly;

-- Step 20: old rates that are far from the rate before
WITH beside AS (
    SELECT rate_date, trim(currency, ' ' || chr(9)) AS currency, central,
           lag(central) OVER (PARTITION BY trim(currency, ' ' || chr(9)) ORDER BY rate_date) AS before,
           lead(central) OVER (PARTITION BY trim(currency, ' ' || chr(9)) ORDER BY rate_date) AS after
    FROM old_rates
)
SELECT rate_date, currency, before, central, after
FROM beside
WHERE (central > 1.5 * before AND central > 1.5 * after)
   OR (central < before / 1.5 AND central < after / 1.5)
ORDER BY rate_date;

-- Step 21: say it once, for everybody
CREATE VIEW orders_lagos AS
WITH local AS (
    SELECT *, placed_at AT TIME ZONE 'UTC' AT TIME ZONE 'Africa/Lagos' AS in_lagos FROM orders
)
SELECT order_id, client_no, symbol, side, quantity, in_lagos,
       CAST(in_lagos AS DATE) AS day,
       CAST(date_trunc('month', in_lagos) AS DATE) AS month
FROM local;

SELECT month, count(*) AS orders FROM orders_lagos GROUP BY month ORDER BY month;

-- Step 22: does every client number have seven digits?
SELECT count(*) AS clients,
       count(*) FILTER (WHERE regexp_full_match(client_no, '[0-9]{7}')) AS seven_digits
FROM clients;

-- Step 23: the first number in a note
SELECT order_id, note, regexp_extract(note, '[0-9]+') AS number
FROM orders
WHERE regexp_matches(note, '[0-9]');
