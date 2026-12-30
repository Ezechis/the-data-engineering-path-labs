-- Look first, and publish then. The line broke, and only 12 trades of 5 January have come.
.read open.sql
BEGIN;
INSERT INTO trades FROM read_csv('in/trades/2027-01-05.csv', types = {'client': 'VARCHAR', 'naira': 'DECIMAL(18,2)'}) LIMIT 12;
SELECT count(*) AS trades, count(DISTINCT branch) AS branches FROM trades WHERE day = '2027-01-05';
-- Four branches should be there. So we do not say COMMIT.
ROLLBACK;
SELECT count(*) AS trades_in_the_table FROM trades;
