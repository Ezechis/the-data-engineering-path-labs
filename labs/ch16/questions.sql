-- The questions of Chapter 16, in the order you need them.
-- Copy one step at a time to DuckDB's prompt, or type it.

-- Step 1: the dollar, up to 21 January
SELECT rate_date, central
FROM fx_rate
WHERE currency = 'US DOLLAR' AND rate_date BETWEEN '2026-01-12' AND '2026-01-21'
ORDER BY rate_date;

-- Step 2: the average over the last five days of the calendar
SELECT avg(central) AS average, count(*) AS rates
FROM fx_rate
WHERE currency = 'US DOLLAR' AND rate_date BETWEEN '2026-01-17' AND '2026-01-21';

-- Step 3: the average over the last five rates
SELECT avg(central) AS average, count(*) AS rates
FROM fx_rate
WHERE currency = 'US DOLLAR' AND rate_date BETWEEN '2026-01-14' AND '2026-01-21';

-- Step 4: which trades were larger than the average trade?
SELECT trade_id, symbol, quantity * price_ngn AS naira
FROM trades
WHERE quantity * price_ngn > (SELECT avg(quantity * price_ngn) FROM trades)
ORDER BY naira DESC;

-- Step 5: a question in brackets that has five answers
SELECT trade_id FROM trades
WHERE quantity = (SELECT quantity FROM trades WHERE symbol = 'BETAOIL');

-- Step 6: what does the firm trade on an average day?
SELECT CAST(avg(naira) AS DECIMAL(12,2)) AS average_day
FROM (
    SELECT trade_date, sum(quantity * price_ngn) AS naira
    FROM trades
    GROUP BY trade_date
);

-- Step 7: the same question, from top to bottom
WITH days AS (
    SELECT trade_date, sum(quantity * price_ngn) AS naira
    FROM trades
    GROUP BY trade_date
)
SELECT CAST(avg(naira) AS DECIMAL(12,2)) AS average_day FROM days;

-- Step 8: three steps, one after the other
WITH in_dollars AS (
    SELECT t.trade_date, t.quantity * t.price_ngn / r.central AS dollars
    FROM trades AS t
    LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR'
),
days AS (
    SELECT trade_date, sum(dollars) AS dollars
    FROM in_dollars
    GROUP BY trade_date
)
SELECT trade_date, CAST(dollars AS DECIMAL(12,2)) AS dollars
FROM days
WHERE dollars > (SELECT avg(dollars) FROM days)
ORDER BY trade_date;

-- Step 9: keep two of the questions, under names of their own
CREATE VIEW trades_in_dollars AS
SELECT t.trade_id, t.trade_date, t.symbol, t.quantity * t.price_ngn / r.central AS dollars
FROM trades AS t
LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR';

CREATE VIEW days_in_dollars AS
SELECT trade_date, count(*) AS trades, CAST(sum(dollars) AS DECIMAL(12,2)) AS dollars
FROM trades_in_dollars
GROUP BY trade_date;

SELECT * FROM days_in_dollars ORDER BY dollars DESC NULLS LAST LIMIT 3;

-- Step 10: each trade in Beta Oil, beside the average of them all
SELECT trade_id, price_ngn,
       CAST(avg(price_ngn) OVER () AS DECIMAL(10,2)) AS average
FROM trades
WHERE symbol = 'BETAOIL'
ORDER BY trade_id;

-- Step 11: each trade beside the total of its own company
SELECT trade_id, symbol, quantity,
       sum(quantity) OVER (PARTITION BY symbol) AS of_company
FROM trades
ORDER BY symbol, trade_id
LIMIT 9;

-- Step 12: three ways to give a place
WITH clients_trades AS (
    SELECT client_no, count(*) AS trades FROM trades GROUP BY client_no
)
SELECT client_no, trades,
       row_number() OVER (ORDER BY trades DESC, client_no) AS row_number,
       rank() OVER (ORDER BY trades DESC) AS rank,
       dense_rank() OVER (ORDER BY trades DESC) AS dense_rank
FROM clients_trades
ORDER BY row_number;

-- Step 13: the newest trade of each company, asked in the wrong place
SELECT symbol, trade_date, price_ngn
FROM trades
WHERE row_number() OVER (PARTITION BY symbol ORDER BY trade_id DESC) = 1;

-- Step 14: the newest trade of each company
WITH placed AS (
    SELECT symbol, trade_date, price_ngn,
           row_number() OVER (PARTITION BY symbol ORDER BY trade_id DESC) AS place
    FROM trades
)
SELECT symbol, trade_date, price_ngn
FROM placed
WHERE place = 1
ORDER BY symbol;

-- Step 15: which rates did the Central Bank's list have more than once?
SELECT rate_date, currency, count(*) AS times
FROM published
GROUP BY rate_date, currency
HAVING count(*) > 1
ORDER BY rate_date;

-- Step 16: give the repeats a place, the newest first
WITH placed AS (
    SELECT id, rate_date, currency, central,
           row_number() OVER (PARTITION BY rate_date, currency ORDER BY id DESC) AS place,
           count(*) OVER (PARTITION BY rate_date, currency) AS times
    FROM published
)
SELECT * FROM placed WHERE times > 1 ORDER BY rate_date, place;

-- Step 17: keep the newest of each, and look at the euro
WITH placed AS (
    SELECT rate_date, currency, central,
           row_number() OVER (PARTITION BY rate_date, currency ORDER BY id DESC) AS place
    FROM published
)
SELECT rate_date, central
FROM placed
WHERE place = 1 AND currency = 'EURO' AND rate_date >= '2026-05-21'
ORDER BY rate_date;

-- Step 18: the euro and its neighbour on the list
SELECT rate_date, id, currency, central
FROM published
WHERE rate_date BETWEEN '2026-05-22' AND '2026-05-26' AND currency <> 'US DOLLAR'
ORDER BY id;

-- Step 19: one of each, if they agree. If they do not, neither
CREATE VIEW rate_once AS
WITH placed AS (
    SELECT rate_date, currency, buying, central, selling,
           row_number() OVER (PARTITION BY rate_date, currency ORDER BY id DESC) AS place,
           min(central) OVER (PARTITION BY rate_date, currency) AS lowest,
           max(central) OVER (PARTITION BY rate_date, currency) AS highest
    FROM published
)
SELECT rate_date, currency, buying, central, selling
FROM placed
WHERE place = 1 AND lowest = highest;

SELECT (SELECT count(*) FROM published) AS published, count(*) AS kept FROM rate_once;

-- Step 20: what a person has to look at
SELECT rate_date, currency, min(central) AS lowest, max(central) AS highest
FROM published
GROUP BY rate_date, currency
HAVING min(central) <> max(central);

-- Step 21: the dollar, and what it was the day before
WITH dollar AS (
    SELECT rate_date, central,
           lag(central) OVER (ORDER BY rate_date) AS day_before
    FROM fx_rate
    WHERE currency = 'US DOLLAR'
)
SELECT rate_date, central, day_before, central - day_before AS change
FROM dollar
WHERE rate_date >= '2026-01-22'
ORDER BY rate_date;

-- Step 22: shares of Delta Foods bought so far
SELECT trade_id, trade_date, quantity,
       sum(quantity) OVER (ORDER BY trade_id) AS so_far
FROM trades
WHERE symbol = 'DELTAFOODS' AND side = 'BUY'
ORDER BY trade_id;

-- Step 23: the average over the last five rates, for every day
SELECT rate_date, central,
       CAST(avg(central) OVER last_five AS DECIMAL(12,2)) AS average,
       count(*) OVER last_five AS rates,
       min(rate_date) OVER last_five AS since
FROM fx_rate
WHERE currency = 'US DOLLAR'
WINDOW last_five AS (ORDER BY rate_date ROWS BETWEEN 4 PRECEDING AND CURRENT ROW)
ORDER BY rate_date
LIMIT 14;

-- Step 24: each day's dollars, and the average of the five trading days before it
SELECT trade_date, dollars,
       CAST(avg(dollars) OVER five_before AS DECIMAL(12,2)) AS average_before,
       count(dollars) OVER five_before AS days_in_it
FROM days_in_dollars
WINDOW five_before AS (ORDER BY trade_date ROWS BETWEEN 5 PRECEDING AND 1 PRECEDING)
ORDER BY trade_date;

-- Step 25: which trades were dearer than the average trade of their own company?
SELECT t.trade_id, t.symbol, t.price_ngn
FROM trades AS t
WHERE t.symbol IN ('BETAOIL', 'CHIBANK')
  AND t.price_ngn > (SELECT avg(o.price_ngn) FROM trades AS o WHERE o.symbol = t.symbol)
ORDER BY t.symbol, t.trade_id;

-- Step 26: every working day of the month, and what is missing on it
WITH RECURSIVE calendar AS (
    SELECT DATE '2026-01-12' AS day
    UNION ALL
    SELECT day + 1 FROM calendar WHERE day < DATE '2026-01-30'
)
SELECT c.day,
       (SELECT count(*) FROM trades AS t WHERE t.trade_date = c.day) AS trades,
       r.central
FROM calendar AS c
LEFT JOIN fx_rate AS r ON r.rate_date = c.day AND r.currency = 'US DOLLAR'
WHERE isodow(c.day) <= 5
ORDER BY c.day
LIMIT 8;
