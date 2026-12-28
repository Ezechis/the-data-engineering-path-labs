-- What each heading of the Central Bank's list means. A person read the bank's page, and wrote it down.
CREATE TABLE inflation_series (
    published_as   VARCHAR  PRIMARY KEY,
    basket         VARCHAR  NOT NULL,
    compared_with  VARCHAR  NOT NULL,
    UNIQUE (basket, compared_with)
);
INSERT INTO inflation_series VALUES
    ('allItemsYearOn', 'all items', 'a year before'),
    ('allItemsAverage', 'all items', 'twelve months'),
    ('foodYearOn', 'food', 'a year before'),
    ('foodAverage', 'food', 'twelve months'),
    ('allItemsLessFrmProdYearOn', 'without farm produce', 'a year before'),
    ('allItemsLessFrmProdAverage', 'without farm produce', 'twelve months'),
    ('allItemsLessFrmProdAndEnergyYearOn', 'without farm produce and energy', 'a year before'),
    ('allItemsLessFrmProdAndEnergyAvg', 'without farm produce and energy', 'twelve months');

-- One figure: how much one basket has gone up, in one month, compared in one way. In per cent.
CREATE TABLE inflation (
    month          DATE          NOT NULL CHECK (day(month) = 1),
    basket         VARCHAR       NOT NULL,
    compared_with  VARCHAR       NOT NULL,
    percent        DECIMAL(6,2)  NOT NULL,
    PRIMARY KEY (month, basket, compared_with)
);
