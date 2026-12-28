-- What has each client traded in March 2026, in naira? One row is a client who has traded.
SELECT client_no, sum(quantity * price_ngn) AS naira
FROM trades
WHERE month(trade_date) = 3
GROUP BY client_no
ORDER BY client_no;
