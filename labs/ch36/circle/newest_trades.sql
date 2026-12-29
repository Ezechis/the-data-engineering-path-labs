-- One row for each trade: the newest thing that the office has said about it (Chapter 16).
SELECT trade_id, trade_date, client_no, symbol, branch_code, quantity, price_ngn, answered_on
FROM {{ source('store', 'answers') }}
QUALIFY row_number() OVER (PARTITION BY trade_id ORDER BY changed_at DESC, answered_on) = 1
