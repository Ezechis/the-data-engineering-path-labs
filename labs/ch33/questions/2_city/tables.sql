-- Naira by city, as it was
SELECT c.city, sum(t.quantity * t.price_ngn) AS naira
FROM trades AS t
JOIN client_history AS c ON c.client_no = t.client_no
                        AND t.trade_date >= c.valid_from AND t.trade_date < c.valid_until
GROUP BY c.city
ORDER BY c.city;
