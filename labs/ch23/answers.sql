-- One way to answer the three questions of Part B, Chapter 23.

-- Question 1: who sits on more than one board?
SELECT name, count(*) AS companies, string_agg(symbol, ', ' ORDER BY symbol) AS which
FROM director
GROUP BY name
HAVING count(*) > 1;

-- Question 2: each company's last dividend, with a line for every company
SELECT c.symbol, max(d.paid_on) AS last_paid, arg_max(d.per_share, d.paid_on) AS per_share
FROM company AS c
LEFT JOIN dividend AS d ON d.symbol = c.symbol
GROUP BY c.symbol
ORDER BY c.symbol;

-- Question 3: the directors in the order of the document
SELECT c.symbol, d.place, d.person.name
FROM 'data/disclosures.json' AS c, unnest(c.directors) WITH ORDINALITY AS d(person, place)
WHERE c.symbol = 'ALPHACEM'
ORDER BY d.place;
