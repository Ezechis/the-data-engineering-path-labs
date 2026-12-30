-- Our clients paid about what everybody paid. In January no share was further off than 2.5 per cent.
-- if not: hold back
WITH ours AS (
    SELECT s.symbol, sum(f.naira) / sum(f.quantity) AS price
    FROM fact_trades AS f JOIN dim_security AS s USING (security_key)
    WHERE f.day = $evening
    GROUP BY s.symbol
)
SELECT printf('%s: %.2f on the exchange, and %.2f for our clients', m.symbol, m.naira / m.shares, o.price) AS what
FROM market AS m JOIN ours AS o USING (symbol)
WHERE m.day = $evening
  AND abs(m.naira / m.shares - o.price) > 0.05 * o.price
ORDER BY m.symbol
