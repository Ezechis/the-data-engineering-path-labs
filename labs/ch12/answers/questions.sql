-- Lab 12, Part B: one way to answer the two questions.

-- Question 1: every sale of Beta Oil Plc, with who sold, where they live, and how many
SELECT t.trade_id, c.name, c.city, t.quantity
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no
JOIN securities AS s ON s.symbol = t.symbol
WHERE s.company = 'Beta Oil Plc'
  AND t.side = 'SELL'
ORDER BY t.trade_id;

-- Question 2: which cautious clients have bought anything? One row for each client
SELECT DISTINCT c.client_no, c.name
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no
WHERE c.risk_profile = 1
  AND t.side = 'BUY'
ORDER BY c.client_no;
