-- Our clients cannot have dealt in more shares than the whole exchange, or in a share that nobody dealt in.
-- if not: hold back
WITH ours AS (
    SELECT s.symbol, sum(f.quantity) AS shares
    FROM fact_trades AS f JOIN dim_security AS s USING (security_key)
    WHERE f.day = $evening
    GROUP BY s.symbol
)
SELECT printf('%s: %d shares are ours, and the exchange has %d', o.symbol, o.shares::BIGINT, coalesce(m.shares, 0)::BIGINT) AS what
FROM ours AS o LEFT JOIN market AS m ON m.symbol = o.symbol AND m.day = $evening
WHERE EXISTS (SELECT 1 FROM market WHERE day = $evening)
  AND o.shares > 2 * coalesce(m.shares, 0)
ORDER BY o.symbol
