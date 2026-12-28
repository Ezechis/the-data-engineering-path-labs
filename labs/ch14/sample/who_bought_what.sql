-- Who traded what, and for how much? One row is a trade.
SELECT t.trade_id, c.name AS client, s.company, t.quantity * t.price_ngn AS naira
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no
JOIN securities AS s ON s.symbol = t.symbol
ORDER BY t.trade_id;
