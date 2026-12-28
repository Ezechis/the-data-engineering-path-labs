-- A table for the rates. Each currency has one row for each day, and no more.
CREATE TABLE fx_rate (
    rate_date  date           NOT NULL,
    currency   text           NOT NULL,
    buying     numeric(12, 4) NOT NULL,
    central    numeric(12, 4) NOT NULL,
    selling    numeric(12, 4) NOT NULL,
    PRIMARY KEY (rate_date, currency)
);
