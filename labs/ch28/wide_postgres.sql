-- For the second reading: 200,000 invented trades in PostgreSQL, once with a remark and once without.
CREATE TABLE wide AS
SELECT n AS trade_no,
       DATE '2026-01-02' + (n * 89 / 200001) AS traded_on,
       (ARRAY['ALPHABANK', 'BETAOIL', 'CROWNCEM', 'DELTAFOODS', 'EKOPOWER'])[1 + n * 7 % 5] AS symbol,
       n * 37 % 5000 + 1 AS quantity,
       (n * 13 % 20000 / 100.0 + 1)::numeric(10, 2) AS price,
       to_char(n * 31 % 2000 + 1, 'FM0000000') AS client_no,
       'client rang twice and asked for the price first, number ' || n AS remark
FROM generate_series(1, 200000) AS n;
CREATE TABLE lean AS SELECT trade_no, traded_on, symbol, quantity, price, client_no FROM wide;
VACUUM ANALYZE wide;
VACUUM ANALYZE lean;
