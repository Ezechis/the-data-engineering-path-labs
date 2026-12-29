-- Step 1: A table that keeps what the bank said, and when it said it
CREATE TABLE IF NOT EXISTS rates_told (
    rate_date  DATE,
    told_on    DATE,
    central    DECIMAL(10,2)  NOT NULL,
    PRIMARY KEY (rate_date, told_on)
);
-- Step 2: Put every list in. What is there already is left alone
INSERT INTO rates_told
SELECT rate_date, CAST(parse_filename(filename, true) AS DATE), central
FROM read_csv('rates/*.csv', filename = true)
ON CONFLICT DO NOTHING;
SELECT * FROM rates_told ORDER BY rate_date, told_on;
-- Step 3: Wednesday's sales in dollars, by a careless join
SELECT sum(s.naira) AS naira, sum(s.naira / r.central)::DECIMAL(12,2) AS dollars
FROM sales AS s
JOIN rates_told AS r ON r.rate_date = s.day
WHERE s.day = '2027-01-13';
-- Step 4: One rate for each day, the one that was told last
CREATE OR REPLACE VIEW rates AS
SELECT rate_date, central, told_on
FROM rates_told
QUALIFY row_number() OVER (PARTITION BY rate_date ORDER BY told_on DESC) = 1;
SELECT * FROM rates ORDER BY rate_date;
-- Step 5: The same sales, with that view
SELECT sum(s.naira) AS naira, sum(s.naira / r.central)::DECIMAL(12,2) AS dollars
FROM sales AS s
JOIN rates AS r ON r.rate_date = s.day
WHERE s.day = '2027-01-13';
-- Step 6: What did we know on Wednesday evening?
SELECT rate_date, central
FROM rates_told
WHERE told_on <= '2027-01-13'
QUALIFY row_number() OVER (PARTITION BY rate_date ORDER BY told_on DESC) = 1
ORDER BY rate_date;
