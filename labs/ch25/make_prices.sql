-- Invent 200,000 prices, 400 shares on 500 working days, and write them down in four formats.
CREATE TABLE prices AS
WITH days AS (
    SELECT CAST(day AS DATE) AS day, row_number() OVER (ORDER BY day) AS d
    FROM range(TIMESTAMP '2024-01-01', TIMESTAMP '2025-12-01', INTERVAL 1 DAY) AS r(day)
    WHERE isodow(day) < 6
)
SELECT day, 'SHARE' || lpad(CAST(s AS VARCHAR), 3, '0') AS symbol,
       CAST(10 + (s * 37) % 400 + ((d * 7 + s * 13) % 97) / 10 AS DECIMAL(12,2)) AS close,
       1000 + (d * 7919 + s * 104729) % 900000 AS volume
FROM days, range(1, 401) AS shares(s)
ORDER BY day, symbol;

COPY prices TO 'big/prices.csv';
COPY prices TO 'big/prices.csv.gz';
COPY prices TO 'big/prices.json';
COPY prices TO 'big/prices.parquet' (ROW_GROUP_SIZE 50000);
