-- Which was the last trade of each client? On the same day, the higher number is later. One row is a client who has traded.
WITH placed AS (
    SELECT client_no, trade_id,
           row_number() OVER (PARTITION BY client_no ORDER BY trade_date DESC, trade_id DESC) AS place
    FROM trades
)
SELECT client_no, trade_id FROM placed
WHERE place = 1
ORDER BY client_no;
