-- table: fact_steps
-- one row is: trade_id
-- never blank: naira
SELECT t.trade_id, t.naira,
       t.day AS day_traded,
       n.day_noted,
       s.settled_on AS day_settled,
       settled.trading_day_no - traded.trading_day_no AS days_taken
FROM fact_trades AS t
JOIN dim_day AS traded ON traded.day = t.day
LEFT JOIN (SELECT trade_id, min(sent_on) AS day_noted FROM contract_notes GROUP BY trade_id) AS n
       ON n.trade_id = t.trade_id
LEFT JOIN settlements AS s ON s.trade_id = t.trade_id
LEFT JOIN dim_day AS settled ON settled.day = s.settled_on
