-- The two million trades of Lab 20, in PostgreSQL. It takes about half a minute.
CREATE TABLE trades AS
SELECT 'T-' || lpad(n::text, 7, '0')                                      AS trade_id,
       DATE '2020-01-01' + n / 1000                                       AS trade_date,
       lpad((n::bigint * 7919 % 50000 + 1)::text, 7, '0')                 AS client_no,
       (ARRAY['ALPHACEM', 'BETAOIL', 'CHIBANK', 'DELTAFOODS'])[n / 7 % 4 + 1] AS symbol,
       n * 37 % 900 + 100                                                 AS quantity,
       (n::bigint * 131 % 40000 / 100.0 + 10)::numeric(10, 2)             AS price_ngn
FROM generate_series(0, 1999999) AS numbers(n);
ANALYZE trades;
CREATE TABLE cash (client_no VARCHAR PRIMARY KEY, balance_ngn INTEGER NOT NULL CHECK (balance_ngn >= 0));
INSERT INTO cash VALUES ('0004127', 100000), ('0083150', 100000);
