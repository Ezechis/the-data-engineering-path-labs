-- A first try. It looks right on a good day.
SELECT t.trade_id, c.name AS client, s.company, t.quantity * t.price_ngn AS naira
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no
JOIN securities AS s ON s.symbol <> 'GREENAGRO'
ORDER BY t.trade_id;
