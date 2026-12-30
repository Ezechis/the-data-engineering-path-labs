-- The register is a database too. These are two of its lists: the versions, and the papers.
.read open.sql
SELECT snapshot_id AS version, commit_message AS why FROM firm.snapshots() ORDER BY version;
SELECT data_file_id AS paper, begin_snapshot AS counts_from, end_snapshot AS until, record_count AS trades
FROM __ducklake_metadata_firm.ducklake_data_file ORDER BY paper;
