-- Questions that the reports share. A view keeps the question, and not the answer.
CREATE VIEW trades_in_dollars AS
SELECT t.trade_id, t.trade_date, t.client_no, t.symbol, t.side,
       -- A week is named by its Monday. Its number would mislead people around New Year.
       CAST(date_trunc('week', t.trade_date) AS DATE) AS week_begins,
       CAST(date_trunc('month', t.trade_date) AS DATE) AS month,
       t.quantity * t.price_ngn AS naira,
       t.quantity * t.price_ngn / r.central AS dollars
FROM trades AS t
LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR';

CREATE VIEW days_in_dollars AS
SELECT trade_date, count(*) AS trades, sum(naira) AS naira,
       CAST(sum(dollars) AS DECIMAL(12,2)) AS dollars,
       count(*) - count(dollars) AS without_a_rate
FROM trades_in_dollars
GROUP BY trade_date;
