-- Bring back what the last version still had and this one has not.
.read open.sql
SET VARIABLE last_good = (SELECT max(snapshot_id) - 1 FROM firm.snapshots());
.mode trash
BEGIN;
INSERT INTO trades (FROM trades AT (VERSION => getvariable('last_good')) EXCEPT FROM trades);
CALL firm.set_commit_message('Ada', 'Everything but Kano is back');
COMMIT;
.mode duckbox
SELECT branch, count(*) AS trades FROM trades GROUP BY branch ORDER BY branch;
SELECT snapshot_id AS version, author, commit_message AS why FROM firm.snapshots() ORDER BY version DESC LIMIT 3;
