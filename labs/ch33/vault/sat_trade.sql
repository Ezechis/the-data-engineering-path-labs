-- table: sat_trade
-- one row is: trade_id
-- points at: trade_id in hub_trade
-- adds up: quantity = SELECT sum(quantity) FROM trades
SELECT trade_id, trade_date, side, quantity, price_ngn FROM trades
