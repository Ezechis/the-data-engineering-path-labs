-- The questions of "Break it on purpose", Chapter 23.

-- Step 1: how many companies are there, if you ask the sheet?
SELECT count(DISTINCT c.symbol) AS companies
FROM 'data/disclosures.json' AS c, unnest(c.directors) AS d(person), unnest(c.dividends) AS v(one);

-- Step 2: dividends for each company, on average
SELECT avg(len(dividends)) AS one_way, sum(len(dividends)) / count(*) AS another_way
FROM 'data/disclosures.json';

-- Step 3: a name with a slip in it
SELECT symbol, listing.bord FROM 'data/disclosures.json';

-- Step 4: the same slip, in a document that is still text
SELECT json ->> '$.symbol' AS symbol, json ->> '$.listing.bord' AS board
FROM read_json_objects('data/disclosures.json')
LIMIT 2;

-- Step 5: a new heading that is still empty, and a figure that is missing under an old one
CREATE TABLE came AS SELECT *, NULL::VARCHAR AS transportYearOn FROM 'data/inflation_2026.json';
UPDATE came SET foodYearOn = NULL WHERE tmonth = 11;
SELECT count(*) AS lines FROM (UNPIVOT came ON COLUMNS(* EXCLUDE (id, tyear, tmonth, period)) INTO NAME field VALUE percent);
SELECT field, count(*) AS lines, count(percent) AS figures
FROM came UNPIVOT INCLUDE NULLS (percent FOR field IN (COLUMNS(* EXCLUDE (id, tyear, tmonth, period))))
GROUP BY field
HAVING count(percent) < count(*)
ORDER BY field;
