-- One row for each client of the brokerage, as on the newest list.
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

-- One row for each trade.
CREATE TABLE trades (
    trade_id    VARCHAR        PRIMARY KEY,
    trade_date  DATE           NOT NULL,
    client_no   VARCHAR        NOT NULL REFERENCES clients (client_no),
    symbol      VARCHAR        NOT NULL REFERENCES securities (symbol),
    side        VARCHAR        NOT NULL CHECK (side IN ('BUY', 'SELL')),
    quantity    INTEGER        NOT NULL CHECK (quantity > 0),
    price_ngn   DECIMAL(10,2)  NOT NULL CHECK (price_ngn > 0)
);

-- One row for each branch.
CREATE TABLE branches (
    branch_code  VARCHAR  PRIMARY KEY,
    branch       VARCHAR  NOT NULL
);

-- One row for each trade that a branch handled. A trade that came through the app is not here.
CREATE TABLE trade_branch (
    trade_id     VARCHAR  PRIMARY KEY REFERENCES trades (trade_id),
    branch_code  VARCHAR  NOT NULL REFERENCES branches (branch_code)
);

-- One row for each contract note that was sent to a client. If one was wrong, another was sent.
CREATE TABLE contract_notes (
    note_no         VARCHAR        PRIMARY KEY,
    trade_id        VARCHAR        NOT NULL REFERENCES trades (trade_id),
    sent_on         DATE           NOT NULL,
    commission_ngn  DECIMAL(12,2)  NOT NULL CHECK (commission_ngn >= 0)
);

-- One row for each day with a rate: how many naira a dollar cost, the central rate.
CREATE TABLE dollar_rate (
    rate_date  DATE           PRIMARY KEY,
    central    DECIMAL(12,4)  NOT NULL CHECK (central > 0)
);
