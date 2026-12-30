-- Put the six weeks into the database.
CREATE TABLE lines      AS SELECT * FROM 'month/lines.csv';
CREATE TABLE letters    AS SELECT * FROM 'month/letters.csv';
CREATE TABLE runs       AS SELECT * FROM 'month/runs.csv';
CREATE TABLE disk       AS SELECT * FROM 'month/disk.csv';
CREATE TABLE half_hours AS SELECT begins_at, row_number() OVER (ORDER BY begins_at) AS number FROM 'month/half_hours.csv';
