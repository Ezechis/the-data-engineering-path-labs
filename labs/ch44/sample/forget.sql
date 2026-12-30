-- Tamuno Briggs is no longer a client, and asks to be taken out of the list.
.read open.sql
.mode trash
BEGIN;
DELETE FROM clients WHERE client = '0073344';
CALL firm.set_commit_message('Ada', 'A client has asked to be taken out');
COMMIT;
.mode duckbox
SET VARIABLE closed = (SELECT version FROM month_ends WHERE month = '2027-01');
SELECT (SELECT count(*) FROM clients WHERE client = '0073344') AS on_the_list_now,
       (SELECT name FROM clients AT (VERSION => getvariable('closed')) WHERE client = '0073344') AS and_in_the_version_of_january;
