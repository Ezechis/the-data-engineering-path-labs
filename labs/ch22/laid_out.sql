SELECT c.name,
       count(*) AS n,
       sum(t.quantity * t.price_ngn) AS x,
       round(sum(t.quantity * t.price_ngn / r.central), 2) AS y
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no
JOIN client_emails AS e ON e.client_no = c.client_no
LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date
WHERE r.currency = 'US DOLLAR'
  AND t.trade_date BETWEEN '2026-01-01' AND '2026-01-30'
  AND c.name <> 'Harmattan Logistics Ltd'
GROUP BY c.name
ORDER BY 3 DESC;
