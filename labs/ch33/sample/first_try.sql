-- table: for_the_branches
-- one row is: trade_id
-- never blank: day, branch, client, city, company
-- adds up: naira = SELECT sum(naira) FROM fact_trades
SELECT f.trade_id, f.day, b.branch, c.client, n.city, s.company, f.side, f.naira
FROM fact_trades AS f
JOIN dim_branch AS b ON b.branch_key = f.branch_key
JOIN dim_client AS c ON c.client_key = f.client_key
JOIN dim_client AS n ON n.client_no = c.client_no AND n.is_newest
JOIN dim_security AS s ON s.security_key = f.security_key
