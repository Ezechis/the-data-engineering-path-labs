-- One row for each client of the brokerage.
CREATE TABLE clients (
    client_no     VARCHAR  PRIMARY KEY,
    name          VARCHAR  NOT NULL,
    city          VARCHAR  NOT NULL,
    risk_profile  INTEGER  NOT NULL CHECK (risk_profile IN (1, 2, 3))
);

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

-- One row for each order: what a client asked for. A trade is what was done.
CREATE TABLE orders (
    order_id   VARCHAR        PRIMARY KEY,
    placed_at  TIMESTAMP      NOT NULL,
    client_no  VARCHAR        NOT NULL REFERENCES clients (client_no),
    symbol     VARCHAR        NOT NULL REFERENCES securities (symbol),
    side       VARCHAR        NOT NULL CHECK (side IN ('BUY', 'SELL')),
    quantity   INTEGER        NOT NULL CHECK (quantity > 0),
    limit_ngn  DECIMAL(10,2)  CHECK (limit_ngn > 0),
    channel    VARCHAR        CHECK (channel IN ('APP', 'PHONE')),
    note       VARCHAR
);
