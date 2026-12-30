-- What our clients own, by sector, at the price of the day.
SELECT p.day, k.sector, sum(h.quantity * p.close) AS worth
FROM holdings AS h
JOIN prices AS p ON p.symbol = h.symbol
JOIN companies AS k ON k.symbol = h.symbol
GROUP BY p.day, k.sector
