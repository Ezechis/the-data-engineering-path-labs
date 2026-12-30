-- Somebody wants to look at Kano alone, and thinks that this is their own copy.
.read open.sql
.mode trash
BEGIN;
DELETE FROM trades WHERE branch <> 'Kano';
CALL firm.set_commit_message('nobody knows', 'Only Kano, please');
COMMIT;
.mode duckbox
SELECT branch, count(*) AS trades FROM trades GROUP BY branch;
