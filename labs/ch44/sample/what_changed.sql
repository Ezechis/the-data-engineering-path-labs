-- What has happened to January since it was closed, and why?
.read open.sql
SET VARIABLE closed = (SELECT version FROM month_ends WHERE month = '2027-01');
SET VARIABLE now = (SELECT max(snapshot_id) FROM firm.snapshots());
SELECT snapshot_id AS entry, change_type AS paper, trade, branch, format('{:,.0f}', naira::DOUBLE) AS naira, commit_message[13:] AS why
FROM ducklake_table_changes('firm', 'main', 'trades', getvariable('closed') + 1, getvariable('now'))
JOIN firm.snapshots() USING (snapshot_id)
WHERE day < '2027-02-01'
ORDER BY entry, trade, paper;
