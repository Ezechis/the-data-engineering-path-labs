-- Step 1: How many trades of Tuesday are in the table?
SELECT count(*) AS trades FROM trades WHERE trade_date = '2027-01-12';
-- Step 2: Take Tuesday out, and put in what Wednesday's answer says about it
BEGIN;
DELETE FROM trades WHERE trade_date = '2027-01-12';
INSERT INTO trades SELECT * FROM 'answers/2027-01-13.csv' WHERE trade_date = '2027-01-12';
COMMIT;
SELECT count(*) AS trades FROM trades WHERE trade_date = '2027-01-12';
