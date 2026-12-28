-- Every rate on the Central Bank's long list, as it came. One row is one line of the list.
-- The list has some days twice for the same currency, so there is no rule against it here.
CREATE TABLE published (
    id         INTEGER        PRIMARY KEY,
    rate_date  DATE           NOT NULL,
    currency   VARCHAR        NOT NULL,
    buying     DECIMAL(12,4)  NOT NULL,
    central    DECIMAL(12,4)  NOT NULL,
    selling    DECIMAL(12,4)  NOT NULL
);

-- Three currencies had another name for a time. A person decided that these are the same.
CREATE TABLE currency_name (
    published_as  VARCHAR  PRIMARY KEY,
    currency      VARCHAR  NOT NULL
);
INSERT INTO currency_name VALUES
    ('DANISH KRONER', 'DANISH KRONA'),
    ('JAPANESE YEN', 'YEN'),
    ('POUND STERLING', 'POUNDS STERLING');

-- One rate for each day and currency. If two central rates disagree, neither is here:
-- only the Central Bank can say which is right. checks/rates_that_disagree.sql lists them.
CREATE VIEW rate_once AS
WITH tidy AS (
    -- Some names have a space or a tab at the end. chr(9) is the tab.
    SELECT id, rate_date, trim(currency, ' ' || chr(9)) AS currency, buying, central, selling
    FROM published
),
named AS (
    SELECT t.id, t.rate_date, coalesce(n.currency, t.currency) AS currency, t.buying, t.central, t.selling
    FROM tidy AS t
    LEFT JOIN currency_name AS n ON n.published_as = t.currency
),
placed AS (
    SELECT rate_date, currency, buying, central, selling,
           row_number() OVER (PARTITION BY rate_date, currency ORDER BY id DESC) AS place,
           min(central) OVER (PARTITION BY rate_date, currency) AS lowest,
           max(central) OVER (PARTITION BY rate_date, currency) AS highest
    FROM named
)
SELECT rate_date, currency, buying, central, selling
FROM placed
WHERE place = 1 AND lowest = highest;
