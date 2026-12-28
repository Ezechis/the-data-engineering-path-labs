-- Take the closing prices that src/read_prices.py could read into the database. Run it as often as you like.
BEGIN;
DELETE FROM prices;
INSERT INTO prices BY NAME
SELECT * FROM read_csv('work/prices.csv', header = true, all_varchar = true);
COMMIT;
