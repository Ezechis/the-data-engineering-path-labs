-- Lab 5: one way of answering the five questions. Try them yourself first.

-- Question 1: the sales desk
SELECT trade_id, quantity
FROM trades
WHERE symbol = 'CHIBANK' AND side = 'SELL'
ORDER BY quantity DESC, trade_id;

-- Question 2: a client statement
SELECT trade_id, trade_date, symbol
FROM trades
WHERE client_no = '0004127' AND side = 'BUY'
ORDER BY trade_date, trade_id;

-- Question 3: small trades
SELECT trade_id, symbol, quantity
FROM trades
WHERE quantity < 1000
ORDER BY quantity, trade_id;

-- Question 4: the BETAOIL register
SELECT DISTINCT client_no
FROM trades
WHERE symbol = 'BETAOIL'
ORDER BY client_no;

-- Question 5: the two largest purchases
SELECT trade_id, symbol, quantity
FROM trades
WHERE side = 'BUY'
ORDER BY quantity DESC, trade_id
LIMIT 2;
