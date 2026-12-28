-- Who traded in January 2026? One row is a client.
SELECT c.client_no, c.name, c.city
FROM clients AS c
WHERE EXISTS (
    SELECT 1 FROM trades AS t
    WHERE t.client_no = c.client_no
      AND t.trade_date >= '2026-01-01' AND t.trade_date < '2026-02-01'
)
ORDER BY c.name, c.client_no;
