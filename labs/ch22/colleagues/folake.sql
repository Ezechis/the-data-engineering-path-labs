-- What has each client traded in March 2026, in naira? One row is a client who has traded.
SELECT client_no, sum(quantity * CAST(price_ngn AS INTEGER)) AS naira
FROM trades
WHERE trade_date >= '2026-03-01' AND trade_date < '2026-04-01'
GROUP BY client_no
ORDER BY client_no;
