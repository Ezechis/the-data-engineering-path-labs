-- The companies come from the documents themselves, so that none is lost.
INSERT INTO company
SELECT symbol, name, sector, listing.board, listing.listed_on
FROM 'data/disclosures.json';

-- One list at a time. Each row takes the symbol of its document with it.
INSERT INTO director
SELECT c.symbol, d.person.name, d.person.role
FROM 'data/disclosures.json' AS c, unnest(c.directors) AS d(person);

INSERT INTO dividend
SELECT c.symbol, d.one.year, d.one.type, d.one.per_share, d.one.payment.date, d.one.payment.currency
FROM 'data/disclosures.json' AS c, unnest(c.dividends) AS d(one);
