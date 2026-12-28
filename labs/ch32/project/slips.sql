-- One row for each slip that the front desk has written: what changed, since when, and when the firm was told.
CREATE TABLE slips (
    slip_no    VARCHAR  PRIMARY KEY,
    client_no  VARCHAR  NOT NULL,
    what       VARCHAR  NOT NULL CHECK (what IN ('city', 'risk_profile', 'opened')),
    new_value  VARCHAR,
    true_from  DATE     NOT NULL,
    told_on    DATE     NOT NULL
);
