-- One way to answer the questions of Lab 16, Part B.

-- Question 1: the largest trade of each client who has traded, by its worth in naira
WITH placed AS (
    SELECT client_no, trade_id, symbol, quantity * price_ngn AS naira,
           row_number() OVER (PARTITION BY client_no ORDER BY quantity * price_ngn DESC, trade_id) AS place
    FROM trades
)
SELECT client_no, trade_id, symbol, naira
FROM placed
WHERE place = 1
ORDER BY client_no;

-- Question 2: each trade in Chi Bank, and how the price had moved since the trade before
SELECT trade_id, trade_date, price_ngn,
       price_ngn - lag(price_ngn) OVER (ORDER BY trade_date, trade_id) AS change
FROM trades
WHERE symbol = 'CHIBANK'
ORDER BY trade_date, trade_id;

-- Question 3: on which days did the firm trade more than twice the average of the five trading days before?
WITH compared AS (
    SELECT trade_date, dollars,
           avg(dollars) OVER five_before AS average_before,
           count(dollars) OVER five_before AS days_in_it
    FROM days_in_dollars
    WINDOW five_before AS (ORDER BY trade_date ROWS BETWEEN 5 PRECEDING AND 1 PRECEDING)
)
SELECT trade_date, dollars, CAST(average_before AS DECIMAL(12,2)) AS average_before, days_in_it
FROM compared
WHERE dollars > 2 * average_before
ORDER BY trade_date;
