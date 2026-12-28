-- The year's trades, one row for each. Only the last note of each trade counts.
CREATE OR REPLACE TABLE trade_report AS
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
