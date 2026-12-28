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

-- The orders by the clock on the wall in Lagos. placed_at is the server's clock, which is UTC.
CREATE VIEW orders_lagos AS
WITH local AS (
    SELECT *, placed_at AT TIME ZONE 'UTC' AT TIME ZONE 'Africa/Lagos' AS in_lagos FROM orders
)
SELECT order_id, client_no, symbol, side, quantity, in_lagos,
       CAST(in_lagos AS DATE) AS day,
       CAST(date_trunc('month', in_lagos) AS DATE) AS month
FROM local;
