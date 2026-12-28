-- Two million invented trades, and the fifty thousand clients who made them.
-- They are worked out from the numbers 0 to 1,999,999, so everybody gets the same ones.
CREATE TABLE clients (
    client_no  VARCHAR  PRIMARY KEY,
    city       VARCHAR  NOT NULL
);
INSERT INTO clients
SELECT format('{:07d}', n), ['Lagos', 'Kano', 'Enugu', 'Jos', 'Abuja'][n % 5 + 1]
FROM range(1, 50001) AS numbers(n);

CREATE TABLE trades AS
SELECT format('T-{:07d}', n)                                      AS trade_id,
       DATE '2020-01-01' + CAST(n // 1000 AS INTEGER)             AS trade_date,
       format('{:07d}', (n * 7919) % 50000 + 1)                   AS client_no,
       ['ALPHACEM', 'BETAOIL', 'CHIBANK', 'DELTAFOODS'][n // 7 % 4 + 1] AS symbol,
       CAST(n * 37 % 900 + 100 AS INTEGER)                        AS quantity,
       CAST(n * 131 % 40000 / 100.0 + 10 AS DECIMAL(10, 2))       AS price_ngn
FROM range(2000000) AS numbers(n);
