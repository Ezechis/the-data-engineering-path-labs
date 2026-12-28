INSERT INTO prices BY NAME
SELECT * FROM read_csv('read/prices.csv', header = true, all_varchar = true);
