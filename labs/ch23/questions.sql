-- The questions of Chapter 23, in order.

-- Step 1: what does DuckDB make of the documents?
DESCRIBE SELECT * EXCLUDE (dividends) FROM 'data/disclosures.json';

-- Step 2: and what is in one dividend?
DESCRIBE SELECT unnest(dividends[1]) FROM 'data/disclosures.json';

-- Step 3: three ways of saying nothing
SELECT symbol, sector, len(directors) AS directors, len(dividends) AS dividends
FROM 'data/disclosures.json'
ORDER BY symbol;

-- Step 4: a field inside a field, and the first of a list
SELECT symbol, listing.board, listing.listed_on, directors[1].name AS first_named
FROM 'data/disclosures.json'
ORDER BY symbol;

-- Step 5: a list becomes rows
SELECT symbol, unnest(directors) AS person
FROM 'data/disclosures.json'
WHERE symbol = 'ALPHACEM';

-- Step 6: the same, for all companies, with a column for each field
SELECT c.symbol, d.person.name, d.person.role
FROM 'data/disclosures.json' AS c, unnest(c.directors) AS d(person)
ORDER BY c.symbol, d.person.name;

-- Step 7: two lists at once, every one with every other
SELECT c.symbol, count(*) AS lines, sum(CAST(v.one.per_share AS DECIMAL(12,2))) AS per_share
FROM 'data/disclosures.json' AS c, unnest(c.directors) AS d(person), unnest(c.dividends) AS v(one)
GROUP BY c.symbol
ORDER BY c.symbol;

-- Step 8: two lists at once, side by side
SELECT symbol, unnest(directors).name AS director, unnest(dividends).per_share AS per_share
FROM 'data/disclosures.json'
WHERE symbol IN ('ALPHACEM', 'BETAOIL');

-- Step 9: the tables, counted and added up
SELECT c.symbol, count(d.year) AS dividends, sum(d.per_share) AS per_share
FROM company AS c
LEFT JOIN dividend AS d ON d.symbol = c.symbol
GROUP BY c.symbol
ORDER BY c.symbol;

-- Step 10: the sheet, as a table
SELECT item, region, change, is_final
FROM 'prices.csv'
WHERE month = 'Mar 2026'
ORDER BY item, region;

-- Step 11: three months, as the Central Bank sends them
SELECT period, allItemsYearOn, foodYearOn, allItemsAverage, foodAverage
FROM 'data/inflation_2026.json'
ORDER BY tyear, tmonth;

-- Step 12: the headings become values
SELECT period, field, percent
FROM (UNPIVOT 'data/inflation_2026.json'
      ON COLUMNS(* EXCLUDE (id, tyear, tmonth, period))
      INTO NAME field VALUE percent)
WHERE period = 'November 2026';

-- Step 13: what each heading means, written down as data
CREATE TABLE series (field VARCHAR PRIMARY KEY, basket VARCHAR NOT NULL, compared_with VARCHAR NOT NULL);
INSERT INTO series VALUES
    ('allItemsYearOn', 'all items', 'a year before'),
    ('allItemsAverage', 'all items', 'twelve months'),
    ('foodYearOn', 'food', 'a year before'),
    ('foodAverage', 'food', 'twelve months'),
    ('allItemsLessFrmProdYearOn', 'without farm produce', 'a year before'),
    ('allItemsLessFrmProdAverage', 'without farm produce', 'twelve months'),
    ('allItemsLessFrmProdAndEnergyYearOn', 'without farm produce and energy', 'a year before'),
    ('allItemsLessFrmProdAndEnergyAvg', 'without farm produce and energy', 'twelve months');
CREATE TABLE inflation AS
SELECT make_date(tyear, tmonth, 1) AS month, s.basket, s.compared_with, CAST(u.percent AS DECIMAL(6,2)) AS percent
FROM (UNPIVOT 'data/inflation_2026.json'
      ON COLUMNS(* EXCLUDE (id, tyear, tmonth, period))
      INTO NAME field VALUE percent) AS u
JOIN series AS s ON s.field = u.field;
SELECT count(*) AS figures, count(DISTINCT month) AS months, count(DISTINCT basket) AS baskets FROM inflation;

-- Step 14: one question over all the baskets
SELECT month, basket, percent
FROM inflation
WHERE compared_with = 'a year before'
QUALIFY row_number() OVER (PARTITION BY month ORDER BY percent DESC) = 1
ORDER BY month;

-- Step 15: and wide again, for a person
PIVOT (SELECT month, basket, percent FROM inflation WHERE compared_with = 'a year before')
ON month USING first(percent)
ORDER BY basket;

-- Step 16: who owns CHIAM?
SELECT owner, stake FROM 'data/ownership.csv' WHERE owned = 'CHIAM' ORDER BY owner;

-- Step 17: follow the lines as far as they go
WITH RECURSIVE chain AS (
    SELECT owned, CAST(stake AS DECIMAL(18,6)) AS stake, owner || ' > ' || owned AS path
    FROM 'data/ownership.csv'
    WHERE owner = 'CHIHOLD'
  UNION ALL
    SELECT o.owned, CAST(c.stake * o.stake AS DECIMAL(18,6)), c.path || ' > ' || o.owned
    FROM chain AS c
    JOIN 'data/ownership.csv' AS o ON o.owner = c.owned
)
SELECT path, stake FROM chain ORDER BY path;

-- Step 18: all the ways together
WITH RECURSIVE chain AS (
    SELECT owned, CAST(stake AS DECIMAL(18,6)) AS stake
    FROM 'data/ownership.csv'
    WHERE owner = 'CHIHOLD'
  UNION ALL
    SELECT o.owned, CAST(c.stake * o.stake AS DECIMAL(18,6))
    FROM chain AS c
    JOIN 'data/ownership.csv' AS o ON o.owner = c.owned
)
SELECT owned, count(*) AS ways, sum(stake) AS stake FROM chain GROUP BY owned ORDER BY owned;

-- Step 19: a circle, and a guard
CREATE TABLE ownership AS SELECT owner, owned, CAST(stake AS DECIMAL(18,6)) AS stake FROM 'data/ownership.csv';
INSERT INTO ownership VALUES ('CHIAM', 'CHIHOLD', 0.05);
WITH RECURSIVE chain AS (
    SELECT owned, stake, [owner, owned] AS path, false AS is_circle
    FROM ownership
    WHERE owner = 'CHIHOLD'
  UNION ALL
    SELECT o.owned, CAST(c.stake * o.stake AS DECIMAL(18,6)), list_append(c.path, o.owned), list_contains(c.path, o.owned)
    FROM chain AS c
    JOIN ownership AS o ON o.owner = c.owned
    WHERE NOT c.is_circle
)
SELECT array_to_string(path, ' > ') AS path, stake, is_circle FROM chain ORDER BY path;
