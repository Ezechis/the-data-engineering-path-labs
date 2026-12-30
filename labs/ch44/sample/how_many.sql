-- How many papers does one question have to open? From Cape Town, each needs two visits of 48 milliseconds.
.read open.sql
SELECT count(*) AS papers, (SELECT count(*) FROM trades) AS trades, round((SELECT count(*) FROM trades) / count(*)) AS in_each,
       round(count(*) * 2 * 0.048, 1) AS seconds_of_waiting
FROM ducklake_list_files('firm', 'trades');
