-- Break it on purpose, Chapter 19.

-- Step 1: the name as the key
CREATE TABLE people (name VARCHAR PRIMARY KEY, city VARCHAR NOT NULL);
INSERT INTO people VALUES ('Kola Bello', 'Ibadan');
INSERT INTO people VALUES ('Kola Bello', 'Abuja');

-- Step 2: a key that means something, and then the meaning changes
CREATE TABLE people_trades (trade_id VARCHAR PRIMARY KEY, name VARCHAR NOT NULL REFERENCES people (name));
INSERT INTO people_trades VALUES ('T-1', 'Kola Bello');
UPDATE people SET name = 'Kolawole Bello' WHERE name = 'Kola Bello';

-- Step 3: look for musa@example.com in boxes that hold lists
SELECT DISTINCT client, emails FROM sheet WHERE emails LIKE '%musa@example.com%' ORDER BY client;
