-- February when it was closed, and February today. The name of the column has changed meanwhile, so each side uses its own.
.read open.sql
SET VARIABLE closed = (SELECT version FROM month_ends WHERE month = '2027-02');
SELECT 'when it was closed' AS february, count(*) AS trades, format('{:,.2f}', sum(naira)) AS naira
FROM trades AT (VERSION => getvariable('closed')) WHERE day BETWEEN '2027-02-01' AND '2027-02-28'
UNION ALL
SELECT 'today', count(*), format('{:,.2f}', sum(naira_paid)) FROM trades WHERE day BETWEEN '2027-02-01' AND '2027-02-28';
