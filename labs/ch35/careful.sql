INSERT INTO trades SELECT * FROM read_csv($answer, header = true, all_varchar = true)
ON CONFLICT (trade_id) DO UPDATE SET
    trade_date = excluded.trade_date, client_no = excluded.client_no, symbol = excluded.symbol,
    side = excluded.side, quantity = excluded.quantity, price_ngn = excluded.price_ngn,
    branch_code = excluded.branch_code, changed_at = excluded.changed_at
WHERE CAST(excluded.changed_at AS TIMESTAMP) >= trades.changed_at
