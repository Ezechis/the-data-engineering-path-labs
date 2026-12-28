-- table: link_trade
-- one row is: trade_id
-- points at: trade_id in hub_trade, client_no in hub_client, symbol in hub_security
SELECT t.trade_id, t.client_no, t.symbol, h.branch_code
FROM trades AS t
LEFT JOIN trade_branch AS h ON h.trade_id = t.trade_id
