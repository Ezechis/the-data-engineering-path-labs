-- What does one evening cost? Its own things, its share of what all use together, and the people.
SET VARIABLE evenings = 22;
SET VARIABLE naira = 1390;            -- for one dollar
CREATE TEMP TABLE read AS
    SELECT sum(gigabytes) FILTER (who = 'evening') / sum(gigabytes) AS share,
           (sum(gigabytes) - 1024) / 1024 * 6.25 AS dollars
    FROM 'in/april.csv' WHERE NOT (who = 'the wall' AND gigabytes > 1);
CREATE TEMP TABLE parts AS
    SELECT 1 AS place, 'its own things, rented' AS part, sum(dollars) * getvariable('naira') AS naira FROM 'in/bill.csv' WHERE bought_for = 'evening'
    UNION ALL
    SELECT 2, 'its share of the depot, the second copy and the warehouse',
           (SELECT share FROM read) * (sum(dollars) + (SELECT dollars FROM read)) * getvariable('naira') FROM 'in/bill.csv' WHERE bought_for = 'shared'
    UNION ALL
    SELECT 3, 'people', sum(hours) * 6000 FROM 'in/hours.csv' WHERE bought_for = 'evening';
SELECT part, format('{:,.0f}', naira) AS in_april, format('{:,.0f}', naira / getvariable('evenings')) AS one_evening
FROM parts
UNION ALL
SELECT 'together', format('{:,.0f}', sum(naira)), format('{:,.0f}', sum(naira) / getvariable('evenings')) FROM parts;
