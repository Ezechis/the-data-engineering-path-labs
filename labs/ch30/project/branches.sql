-- One row for each branch.
CREATE TABLE branches (
    branch_code  VARCHAR  PRIMARY KEY,
    branch       VARCHAR  NOT NULL
);

-- One row for each trade that a branch handled. A trade that came through the app is not here.
CREATE TABLE trade_branch (
    trade_id     VARCHAR  PRIMARY KEY REFERENCES trades (trade_id),
    branch_code  VARCHAR  NOT NULL REFERENCES branches (branch_code)
);

-- One row for each contract note that was sent to a client. If one was wrong, another was sent.
CREATE TABLE contract_notes (
    note_no         VARCHAR        PRIMARY KEY,
    trade_id        VARCHAR        NOT NULL REFERENCES trades (trade_id),
    sent_on         DATE           NOT NULL,
    commission_ngn  DECIMAL(12,2)  NOT NULL CHECK (commission_ngn >= 0)
);

-- Every trade once, with the words and the numbers that people ask about.
-- docs/questions.md says what "branch" and "commission" mean here. A trade whose note is not sent yet has no commission.
CREATE VIEW trade_report AS
WITH last_note AS (
    SELECT trade_id, commission_ngn,
           row_number() OVER (PARTITION BY trade_id ORDER BY note_no DESC) AS place
    FROM contract_notes
)
SELECT t.trade_id, t.trade_date,
       coalesce(b.branch, 'The app') AS branch,
       c.client_no, c.name AS client,
       s.company, coalesce(s.sector, 'Not known') AS sector,
       t.side,
       t.quantity * t.price_ngn AS naira,
       n.commission_ngn
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no
JOIN securities AS s ON s.symbol = t.symbol
LEFT JOIN trade_branch AS h ON h.trade_id = t.trade_id
LEFT JOIN branches AS b ON b.branch_code = h.branch_code
LEFT JOIN last_note AS n ON n.trade_id = t.trade_id AND n.place = 1;
