WITH lines AS (
    SELECT client_no, city, true_from,
           lead(true_from, 1, DATE '9999-12-31') OVER (PARTITION BY client_no ORDER BY true_from) AS until
    FROM sat_client
)
SELECT c.city, sum(t.quantity * t.price_ngn) AS naira
FROM link_trade AS l
JOIN sat_trade AS t ON t.trade_id = l.trade_id
JOIN lines AS c ON c.client_no = l.client_no AND t.trade_date >= c.true_from AND t.trade_date < c.until
GROUP BY c.city
ORDER BY c.city;
