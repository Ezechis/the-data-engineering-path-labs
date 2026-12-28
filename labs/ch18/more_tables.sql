-- What three clients own, and what is in their accounts. Invented for this lab.
-- The two CHECKs say what must never happen: nobody owns less than nothing.
CREATE TABLE holdings (
    client_no  VARCHAR  NOT NULL REFERENCES clients (client_no),
    symbol     VARCHAR  NOT NULL REFERENCES securities (symbol),
    quantity   INTEGER  NOT NULL CHECK (quantity >= 0),
    PRIMARY KEY (client_no, symbol)
);

CREATE TABLE cash (
    client_no    VARCHAR        PRIMARY KEY REFERENCES clients (client_no),
    balance_ngn  DECIMAL(14,2)  NOT NULL CHECK (balance_ngn >= 0)
);

COPY holdings FROM 'data/holdings.csv' (HEADER);
COPY cash FROM 'data/cash.csv' (HEADER);
