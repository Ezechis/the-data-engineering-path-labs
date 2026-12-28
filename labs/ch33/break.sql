-- Step 1: a correction, made by hand in the star
UPDATE dim_security SET sector = 'Consumer goods' WHERE symbol = 'GREENAGRO';

-- Step 2: which sector has Green Agro?
SELECT symbol, sector FROM dim_security WHERE symbol = 'GREENAGRO';

-- Step 3: a second wide table, made in a hurry from the newest list
CREATE OR REPLACE TABLE emekas_sheet AS
SELECT t.trade_id, c.city, t.quantity * t.price_ngn AS naira
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no;

-- Step 4: two sheets, one question
SELECT coalesce(w.city, e.city) AS city, w.naira AS wide_trades, e.naira AS emekas_sheet
FROM (SELECT city, sum(naira) AS naira FROM wide_trades GROUP BY city) AS w
FULL JOIN (SELECT city, sum(naira) AS naira FROM emekas_sheet GROUP BY city) AS e ON e.city = w.city
WHERE w.naira IS DISTINCT FROM e.naira
ORDER BY city;
