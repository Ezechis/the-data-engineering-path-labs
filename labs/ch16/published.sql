-- 25 real rates, as the Central Bank of Nigeria's list had them on 26 December 2026. Nothing is changed.
-- There is no rule against repeats here, because the list has some. That is what the chapter is about.
CREATE TABLE published (
    id         INTEGER        PRIMARY KEY,
    rate_date  DATE           NOT NULL,
    currency   VARCHAR        NOT NULL,
    buying     DECIMAL(12,4)  NOT NULL,
    central    DECIMAL(12,4)  NOT NULL,
    selling    DECIMAL(12,4)  NOT NULL
);
COPY published FROM 'data/published.csv' (HEADER);
