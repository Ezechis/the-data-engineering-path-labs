-- What goes into the letter to a client.
SELECT v.trade_id, v.day, c.client_no, c.name, v.symbol, v.naira,
       CAST(v.naira * 0.0135 AS DECIMAL(18, 2)) AS commission
FROM trades_valued AS v
JOIN clients AS c ON c.client_no = v.client_no
