-- One row for each broker of the firm.
CREATE TABLE brokers (
    broker_id  INTEGER  PRIMARY KEY,
    name       VARCHAR  NOT NULL,
    extension  VARCHAR  NOT NULL
);

-- One row for each client. The number is made up by us, and has always seven digits.
CREATE TABLE clients (
    client_no  VARCHAR  PRIMARY KEY CHECK (regexp_full_match(client_no, '[0-9]{7}')),
    name       VARCHAR  NOT NULL,
    city       VARCHAR  NOT NULL
);

-- One row for each pair of a client and an address.
CREATE TABLE client_emails (
    client_no  VARCHAR  NOT NULL REFERENCES clients (client_no),
    email      VARCHAR  NOT NULL CHECK (email LIKE '%_@_%' AND email NOT LIKE '%,%'),
    PRIMARY KEY (client_no, email)
);

-- One row for each company whose shares can be traded.
CREATE TABLE securities (
    symbol   VARCHAR  PRIMARY KEY,
    company  VARCHAR  NOT NULL UNIQUE
);

-- One row for each trade. It points at one client, one broker and one company.
-- There is no column for the amount: it is quantity * price_ngn.
CREATE TABLE trades (
    trade_id    VARCHAR        PRIMARY KEY,
    trade_date  DATE           NOT NULL,
    client_no   VARCHAR        NOT NULL REFERENCES clients (client_no),
    broker_id   INTEGER        NOT NULL REFERENCES brokers (broker_id),
    symbol      VARCHAR        NOT NULL REFERENCES securities (symbol),
    side        VARCHAR        NOT NULL CHECK (side IN ('BUY', 'SELL')),
    quantity    INTEGER        NOT NULL CHECK (quantity > 0),
    price_ngn   DECIMAL(10,2)  NOT NULL CHECK (price_ngn > 0)
);
