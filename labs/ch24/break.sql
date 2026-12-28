-- Step 1: a key does not see that two names are the same
CREATE TABLE director (name VARCHAR PRIMARY KEY);
INSERT INTO director SELECT name FROM 'data/names.csv' WHERE came_from IN ('web form', 'phone');
SELECT name FROM director;

-- Step 2: milliseconds for seconds
SELECT to_timestamp(1769727600000) AT TIME ZONE 'UTC' AS far_away;
