-- Six tables, put together at the first try. Section 30.9 counts what comes out.
CREATE OR REPLACE TABLE trade_report AS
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
LEFT JOIN contract_notes AS n ON n.trade_id = t.trade_id;
