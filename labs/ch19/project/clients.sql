-- One row for each client of the brokerage.
CREATE TABLE clients (
    client_no     VARCHAR  PRIMARY KEY CHECK (regexp_full_match(client_no, '[0-9]{7}')),
    name          VARCHAR  NOT NULL,
    city          VARCHAR  NOT NULL,
    risk_profile  INTEGER  NOT NULL CHECK (risk_profile IN (1, 2, 3))
);
