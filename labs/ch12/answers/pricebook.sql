-- The trader's price book, from section 4.6. One way to write it.

-- One row for each item, together with the unit she sells it in.
CREATE TABLE items (
    item_id  VARCHAR  PRIMARY KEY,
    name     VARCHAR  NOT NULL,
    unit     VARCHAR  NOT NULL
);

-- One row for each item on each day.
CREATE TABLE prices (
    price_date  DATE     NOT NULL,
    item_id     VARCHAR  NOT NULL REFERENCES items (item_id),
    price_ngn   INTEGER  NOT NULL CHECK (price_ngn > 0),
    PRIMARY KEY (price_date, item_id)
);
