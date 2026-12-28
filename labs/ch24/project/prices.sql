-- One share on one day. If nobody traded it, there is no closing price.
CREATE TABLE prices (
    day             DATE           NOT NULL,
    symbol          VARCHAR        NOT NULL,
    previous        DECIMAL(12,2)  NOT NULL CHECK (previous > 0),
    close           DECIMAL(12,2)  CHECK (close > 0),
    change_percent  DECIMAL(6,2),
    volume          BIGINT         NOT NULL CHECK (volume >= 0),
    value_ngn       DECIMAL(18,2)  NOT NULL CHECK (value_ngn >= 0),
    PRIMARY KEY (day, symbol)
);
