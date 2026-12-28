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
