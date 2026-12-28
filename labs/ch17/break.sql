-- Break it on purpose, Chapter 17.

-- Step 1: put the days in order, while they are still text
SELECT line, day FROM old_sheet ORDER BY day;

-- Step 2: the largest quantity, while the quantities are still text
SELECT max(quantity) AS largest FROM old_sheet WHERE quantity <> 'n/a';

-- Step 3: how many shares are on the sheet? With nothing said about what was not read
SELECT sum(TRY_CAST(quantity AS INTEGER)) AS shares FROM old_sheet;

-- Step 4: the week of each trade, by year and number, for a sheet that goes over New Year
SELECT year(day) || '-W' || week(day) AS label, count(*) AS days
FROM (SELECT CAST(range AS DATE) AS day FROM range(DATE '2025-12-22', DATE '2026-01-05', INTERVAL 1 DAY))
GROUP BY label
ORDER BY label;
