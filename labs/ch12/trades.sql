-- One row for each company whose shares the clients can trade.
CREATE TABLE securities (
    symbol   VARCHAR  PRIMARY KEY,
    company  VARCHAR  NOT NULL,
    sector   VARCHAR
);

-- One row for each trade. It points at one client and one company.
CREATE TABLE trades (
    trade_id    VARCHAR        PRIMARY KEY,
    trade_date  DATE           NOT NULL,
    client_no   VARCHAR        NOT NULL REFERENCES clients (client_no),
    symbol      VARCHAR        NOT NULL REFERENCES securities (symbol),
    side        VARCHAR        NOT NULL CHECK (side IN ('BUY', 'SELL')),
    quantity    INTEGER        NOT NULL CHECK (quantity > 0),
    price_ngn   DECIMAL(10,2)  NOT NULL CHECK (price_ngn > 0)
);
