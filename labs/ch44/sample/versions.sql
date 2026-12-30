.read open.sql
FROM month_ends ORDER BY month;
SELECT snapshot_id AS version, author, commit_message AS why FROM firm.snapshots() WHERE author <> 'Ada' ORDER BY version;
