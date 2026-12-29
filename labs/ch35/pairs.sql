-- Step 1: Tuesday's page as it was made on Tuesday evening, in a table with a key
ATTACH IF NOT EXISTS 'office.duckdb' AS office (READ_ONLY);
CREATE OR REPLACE TABLE by_key (day DATE, branch VARCHAR, symbol VARCHAR, trades INTEGER, naira DECIMAL(18,2),
                                PRIMARY KEY (day, branch, symbol));
INSERT INTO by_key FROM sales WHERE day = '2027-01-12';
SELECT branch, symbol, trades, naira FROM by_key WHERE symbol = 'ALPHACEM' ORDER BY branch;
-- Step 2: The same day once more, on Friday, with an upsert
INSERT INTO by_key
SELECT trade_date, coalesce(branch_code, 'APP'), symbol, count(*), sum(quantity * price_ngn)
FROM office.trades
WHERE trade_date = '2027-01-12'
GROUP BY ALL
ON CONFLICT (day, branch, symbol) DO UPDATE SET trades = excluded.trades, naira = excluded.naira;
SELECT branch, symbol, trades, naira FROM by_key WHERE symbol = 'ALPHACEM' ORDER BY branch;
-- Step 3: What the office says about Tuesday, and what this page says
SELECT (SELECT sum(quantity * price_ngn) FROM office.trades WHERE trade_date = '2027-01-12') AS the_office,
       (SELECT sum(naira) FROM by_key) AS this_page;
