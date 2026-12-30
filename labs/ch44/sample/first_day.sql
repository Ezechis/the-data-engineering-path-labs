.read open.sql
.mode trash
CREATE TABLE IF NOT EXISTS trades (trade INTEGER, day DATE, branch VARCHAR, client VARCHAR, company VARCHAR, quantity INTEGER, naira DECIMAL(18,2));
BEGIN;
INSERT INTO trades FROM read_csv('in/trades/2027-01-04.csv', types = {'client': 'VARCHAR', 'naira': 'DECIMAL(18,2)'});
CALL firm.set_commit_message('Ada', 'Evening of 2027-01-04');
COMMIT;
.mode duckbox
SELECT count(*) AS trades, format('{:,.2f}', sum(naira)) AS naira FROM trades;
