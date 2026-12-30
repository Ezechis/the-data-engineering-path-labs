-- Somebody corrects the number of January by hand, and hits the key beside it.
.read open.sql
UPDATE month_ends SET version = version + 1 WHERE month = '2027-01';
SET VARIABLE closed = (SELECT version FROM month_ends WHERE month = '2027-01');
SELECT count(*) AS trades FROM trades AT (VERSION => getvariable('closed'));
