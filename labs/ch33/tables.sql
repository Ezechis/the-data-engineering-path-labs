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

-- One row for each client and share that was held at the end of 2025.
CREATE TABLE opening_holdings (
    client_no  VARCHAR  NOT NULL REFERENCES clients (client_no),
    symbol     VARCHAR  NOT NULL REFERENCES securities (symbol),
    quantity   INTEGER  NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (client_no, symbol)
);

-- One row for each share and month: its price on the last trading day.
CREATE TABLE month_ends (
    day     DATE           NOT NULL,
    symbol  VARCHAR        NOT NULL REFERENCES securities (symbol),
    close   DECIMAL(10,2)  NOT NULL CHECK (close > 0),
    PRIMARY KEY (day, symbol)
);

-- One row for each public holiday of 2026.
CREATE TABLE public_holidays (
    day   DATE     PRIMARY KEY,
    name  VARCHAR  NOT NULL
);

-- One row for each client on each list that the front office has sent.
CREATE TABLE client_lists (
    list_day      DATE     NOT NULL,
    client_no     VARCHAR  NOT NULL,
    name          VARCHAR  NOT NULL,
    city          VARCHAR  NOT NULL,
    risk_profile  INTEGER  NOT NULL,
    PRIMARY KEY (list_day, client_no)
);

-- One row for each slip that the front desk has written: what changed, since when, and when the firm was told.
CREATE TABLE slips (
    slip_no    VARCHAR  PRIMARY KEY,
    client_no  VARCHAR  NOT NULL,
    what       VARCHAR  NOT NULL CHECK (what IN ('city', 'risk_profile', 'opened')),
    new_value  VARCHAR,
    true_from  DATE     NOT NULL,
    told_on    DATE     NOT NULL
);

-- One row for each client of the smaller firm, as they were taken over from its sheet.
CREATE TABLE smaller_firm_clients (
    client_no  VARCHAR  PRIMARY KEY,
    name       VARCHAR  NOT NULL,
    city       VARCHAR  NOT NULL
);

-- One row for each person who has a number in both firms. Somebody has decided it, and says why.
CREATE TABLE same_person (
    client_no   VARCHAR  NOT NULL REFERENCES clients (client_no),
    smaller_no  VARCHAR  NOT NULL REFERENCES smaller_firm_clients (client_no),
    decided_by  VARCHAR  NOT NULL,
    decided_on  DATE     NOT NULL,
    because     VARCHAR  NOT NULL,
    PRIMARY KEY (client_no, smaller_no)
);
