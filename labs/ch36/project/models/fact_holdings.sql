WITH moves AS (
    SELECT DATE '2025-12-31' AS day, client_no, symbol, quantity
    FROM {{ source('brokerage', 'opening_holdings') }}
    UNION ALL
    SELECT trade_date, client_no, symbol, CASE side WHEN 'BUY' THEN quantity ELSE -quantity END
    FROM {{ source('brokerage', 'trades') }}
),
held AS (
    SELECT e.day, m.client_no, e.symbol, sum(m.quantity) AS quantity, any_value(e.close) AS close
    FROM {{ source('brokerage', 'month_ends') }} AS e
    JOIN moves AS m ON m.symbol = e.symbol AND m.day <= e.day
    GROUP BY e.day, m.client_no, e.symbol
    HAVING sum(m.quantity) > 0
)
SELECT h.day, c.client_key, s.security_key,
       CAST(h.quantity AS INTEGER) AS quantity,
       h.quantity * h.close AS naira
FROM held AS h
LEFT JOIN {{ ref('dim_client') }} AS c ON c.client_no = h.client_no
                       AND h.day >= c.valid_from AND h.day < c.valid_until
LEFT JOIN {{ ref('dim_security') }} AS s ON s.symbol = h.symbol
