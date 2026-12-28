-- 27 real rates from the old end of the Central Bank of Nigeria's list. Nothing is changed.
CREATE TABLE old_rates (
    id         INTEGER        PRIMARY KEY,
    rate_date  DATE           NOT NULL,
    currency   VARCHAR        NOT NULL,
    central    DECIMAL(12,4)  NOT NULL
);
COPY old_rates FROM 'data/old_rates.csv' (HEADER);

-- An invented sheet that somebody at a branch kept by hand. Every box is text, because nothing else would fit.
CREATE TABLE old_sheet (
    line      INTEGER  PRIMARY KEY,
    day       VARCHAR,
    symbol    VARCHAR,
    quantity  VARCHAR,
    price     VARCHAR
);
COPY old_sheet FROM 'data/old_sheet.csv' (HEADER);
