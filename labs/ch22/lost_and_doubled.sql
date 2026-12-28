-- How often is each trade in the old report? One row is one answer to that: not at all, once, or twice.
WITH in_report AS (
    SELECT t.trade_id, count(*) AS times
    FROM trades AS t
    JOIN client_emails AS e ON e.client_no = t.client_no
    JOIN clients AS c ON c.client_no = t.client_no
    LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date
    WHERE r.currency = 'US DOLLAR'
      AND t.trade_date BETWEEN '2026-01-01' AND '2026-01-30'
      AND c.name <> 'Harmattan Logistics Ltd'
    GROUP BY t.trade_id
)
SELECT coalesce(i.times, 0) AS times,
       count(*) AS trades,
       sum(t.quantity * t.price_ngn) AS naira
FROM trades AS t
LEFT JOIN in_report AS i ON i.trade_id = t.trade_id
GROUP BY ALL
ORDER BY times;
