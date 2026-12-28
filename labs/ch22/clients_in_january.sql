-- How much did each client trade in January 2026, in naira and in dollars?
-- One row is a client who traded in that month.
-- The dollars leave out trades on a day without a rate. without_a_rate says how many those are.
SELECT c.client_no, c.name,
       count(*) AS trades,
       sum(t.quantity * t.price_ngn) AS naira,
       CAST(sum(t.quantity * t.price_ngn / r.central) AS DECIMAL(12,2)) AS dollars,
       count(*) - count(r.central) AS without_a_rate
FROM trades AS t
JOIN clients AS c ON c.client_no = t.client_no
LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR'
WHERE t.trade_date >= DATE '2026-01-01' AND t.trade_date < DATE '2026-02-01'
GROUP BY c.client_no, c.name
ORDER BY naira DESC, c.client_no;
