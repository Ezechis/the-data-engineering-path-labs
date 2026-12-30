-- Everything as it came, side by side. Nobody has looked at it yet.
CREATE OR REPLACE TABLE came AS
SELECT CAST(parse_filename(filename, true) AS DATE) AS day,
       symbol, before, close, shares, deals, naira
FROM read_csv('lists/*.csv', union_by_name = true, filename = true,
              types = {'before': 'DECIMAL(12,2)', 'close': 'DECIMAL(12,2)', 'shares': 'BIGINT',
                       'deals': 'BIGINT', 'naira': 'DECIMAL(18,2)'});

CREATE OR REPLACE TABLE companies AS FROM 'companies.csv';
CREATE OR REPLACE TABLE totals AS
FROM read_csv('totals.csv', types = {'naira': 'DECIMAL(18,2)'});
CREATE OR REPLACE TABLE ours AS
FROM read_csv('ours.csv', types = {'price_ngn': 'DECIMAL(12,2)'});

-- The days on which a list should come: Monday to Friday, without the holidays that we know of
CREATE OR REPLACE TABLE open_days AS
SELECT CAST(day AS DATE) AS day
FROM generate_series(DATE '2026-11-02', DATE '2027-02-02', INTERVAL 1 DAY) AS all_days (day)
WHERE isodow(day) < 6
  AND CAST(day AS DATE) NOT IN (SELECT day FROM 'holidays.csv');

SELECT count(*) AS rows_that_came, count(DISTINCT day) AS lists,
       (SELECT count(*) FROM open_days) AS open_days
FROM came;
