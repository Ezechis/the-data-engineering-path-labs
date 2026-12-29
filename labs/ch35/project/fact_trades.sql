-- table: fact_trades
-- one row is: trade_id
-- slice: day
-- never blank: side, quantity, naira
-- adds up: naira = SELECT sum(quantity * price_ngn) FROM trades
-- points at: day in dim_day, client_key in dim_client, security_key in dim_security, branch_key in dim_branch
WITH last_note AS (
    SELECT trade_id, max_by(commission_ngn, note_no) AS commission_ngn
    FROM contract_notes
    GROUP BY trade_id
)
SELECT t.trade_id,
       t.trade_date AS day, c.client_key, s.security_key, b.branch_key,
       t.side, t.quantity,
       t.quantity * t.price_ngn AS naira,
       n.commission_ngn
FROM trades AS t
LEFT JOIN trade_branch AS h ON h.trade_id = t.trade_id
LEFT JOIN last_note AS n ON n.trade_id = t.trade_id
LEFT JOIN dim_client AS c ON c.client_no = t.client_no
                       AND t.trade_date >= c.valid_from AND t.trade_date < c.valid_until
LEFT JOIN dim_security AS s ON s.symbol = t.symbol
LEFT JOIN dim_branch AS b ON b.branch_code = coalesce(h.branch_code, 'APP')
