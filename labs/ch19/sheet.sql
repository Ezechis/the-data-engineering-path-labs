-- The sheet of the small firm, exactly as it came. One line is one trade.
CREATE TABLE sheet (
    line        INTEGER  PRIMARY KEY,
    trade_date  DATE,
    client      VARCHAR,
    city        VARCHAR,
    emails      VARCHAR,
    broker      VARCHAR,
    extension   VARCHAR,
    symbol      VARCHAR,
    company     VARCHAR,
    side        VARCHAR,
    quantity    INTEGER,
    price_ngn   DECIMAL(10,2),
    amount_ngn  DECIMAL(14,2)
);
COPY sheet FROM 'data/sheet.csv' (HEADER);
