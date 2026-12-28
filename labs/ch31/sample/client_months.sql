-- table: client_months
-- one row is: month, client_key
-- never blank: trades, naira
-- points at: client_key in dim_client
-- adds up: naira = SELECT sum(naira) FROM fact_trades
SELECT d.month, f.client_key, count(*) AS trades, sum(f.naira) AS naira
FROM fact_trades AS f
JOIN dim_day AS d ON d.day = f.day
GROUP BY d.month, f.client_key
