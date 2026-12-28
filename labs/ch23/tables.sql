-- One table for the companies, and one for each list inside a document.
CREATE TABLE company (
    symbol     VARCHAR  PRIMARY KEY,
    name       VARCHAR  NOT NULL,
    sector     VARCHAR,
    board      VARCHAR,
    listed_on  DATE     NOT NULL
);

CREATE TABLE director (
    symbol  VARCHAR  NOT NULL REFERENCES company (symbol),
    name    VARCHAR  NOT NULL,
    role    VARCHAR  NOT NULL,
    PRIMARY KEY (symbol, name)
);

CREATE TABLE dividend (
    symbol     VARCHAR        NOT NULL REFERENCES company (symbol),
    year       INTEGER        NOT NULL,
    type       VARCHAR        NOT NULL,
    per_share  DECIMAL(12,2)  NOT NULL CHECK (per_share > 0),
    paid_on    DATE           NOT NULL,
    currency   VARCHAR        NOT NULL,
    PRIMARY KEY (symbol, year, type)
);
