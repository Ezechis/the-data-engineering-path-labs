-- From the sheet to the five tables. The sheet itself stays as it came.
CREATE TABLE decided AS SELECT * FROM sheet;

-- What people decided, after asking. The names and dates are in the chapter.
UPDATE decided SET extension = '214' WHERE broker = 'Ngozi Eze';
UPDATE decided SET city = 'Asaba' WHERE client = 'Chidinma Okeke';
UPDATE decided SET company = 'Beta Oil Plc' WHERE symbol = 'BETAOIL';

INSERT INTO brokers
SELECT row_number() OVER (ORDER BY broker), broker, extension
FROM (SELECT DISTINCT broker, extension FROM decided);

INSERT INTO clients
SELECT format('{:07d}', 300000 + row_number() OVER (ORDER BY client)), client, city
FROM (SELECT DISTINCT client, city FROM decided);

INSERT INTO client_emails
SELECT c.client_no, d.email
FROM (SELECT DISTINCT client, unnest(string_split(emails, ', ')) AS email FROM decided) AS d
JOIN clients AS c ON c.name = d.client;

INSERT INTO securities
SELECT DISTINCT symbol, company FROM decided;

INSERT INTO trades
SELECT format('K-{:04d}', d.line), d.trade_date, c.client_no, b.broker_id, d.symbol, d.side, d.quantity, d.price_ngn
FROM decided AS d
JOIN clients AS c ON c.name = d.client
JOIN brokers AS b ON b.name = d.broker;

DROP TABLE decided;

-- The sheet again, put together from the tables. People who liked the sheet can go on using it.
CREATE VIEW sheet_again AS
SELECT CAST(right(t.trade_id, 4) AS INTEGER) AS line, t.trade_date, c.name AS client, c.city,
       (SELECT string_agg(e.email, ', ' ORDER BY e.email) FROM client_emails AS e WHERE e.client_no = c.client_no) AS emails,
       b.name AS broker, b.extension, t.symbol, s.company, t.side, t.quantity, t.price_ngn,
       CAST(t.quantity * t.price_ngn AS DECIMAL(14,2)) AS amount_ngn
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no
JOIN brokers AS b ON b.broker_id = t.broker_id
JOIN securities AS s ON s.symbol = t.symbol;
