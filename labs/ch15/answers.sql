-- One way to answer the questions of Lab 15, Part B.

-- Question 1: each client who has traded, with the number of trades and the money
SELECT c.client_no, c.name, count(*) AS trades, sum(t.quantity * t.price_ngn) AS naira
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no
GROUP BY c.client_no, c.name
ORDER BY naira DESC;

-- Question 2: what did buyers of CHIBANK pay for one share?
SELECT CAST(sum(quantity * price_ngn) / sum(quantity) AS DECIMAL(10,2)) AS paid_for_one_share,
       CAST(avg(price_ngn) AS DECIMAL(10,2)) AS average_of_prices
FROM trades
WHERE symbol = 'CHIBANK' AND side = 'BUY';

-- Question 3: on which days did the firm trade for more than 300,000 naira?
SELECT trade_date, sum(quantity * price_ngn) AS naira
FROM trades
GROUP BY trade_date
HAVING sum(quantity * price_ngn) > 300000
ORDER BY trade_date;
