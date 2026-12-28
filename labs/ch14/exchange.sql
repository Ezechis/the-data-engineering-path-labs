-- What the exchange says that the firm traded in January. Invented.
-- our_ref is our own trade number, if the exchange was told it.
CREATE TABLE their_trades (
    exchange_ref  VARCHAR        PRIMARY KEY,
    our_ref       VARCHAR,
    trade_date    DATE           NOT NULL,
    symbol        VARCHAR        NOT NULL,
    side          VARCHAR        NOT NULL,
    quantity      INTEGER        NOT NULL,
    price_ngn     DECIMAL(10,2)  NOT NULL
);

COPY their_trades FROM 'data/their_trades.csv' (HEADER);
