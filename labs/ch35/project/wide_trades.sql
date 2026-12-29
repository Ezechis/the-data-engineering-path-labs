-- table: wide_trades
-- one row is: trade_id
-- slice: day
-- never blank: day, month, branch, client_no, client, city, risk_profile, company, sector, naira
-- adds up: naira = SELECT sum(naira) FROM fact_trades
SELECT f.trade_id, f.day, d.month, d.month_name, d.weekday,
       b.branch,
       c.client_no, c.client, c.city, c.risk_profile,
       s.symbol, s.company, s.sector,
       f.side, f.quantity, f.naira, f.commission_ngn
FROM fact_trades AS f
JOIN dim_day AS d ON d.day = f.day
JOIN dim_branch AS b ON b.branch_key = f.branch_key
JOIN dim_client AS c ON c.client_key = f.client_key
JOIN dim_security AS s ON s.security_key = f.security_key
