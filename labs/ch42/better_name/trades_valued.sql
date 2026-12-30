-- Each trade of ours, and what it was worth.
SELECT t.trade_id, t.day, t.branch, t.client_no, t.symbol,
       t.quantity * t.price_ngn AS naira,
       CAST(t.quantity * t.price_ngn / d.naira_per_dollar AS DECIMAL(18, 2)) AS dollars
FROM trades AS t
JOIN dollar AS d ON d.day = t.day
