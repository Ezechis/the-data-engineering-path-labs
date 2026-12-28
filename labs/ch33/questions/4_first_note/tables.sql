-- The first note of trade T-1062
SELECT min_by(commission_ngn, note_no) AS commission FROM contract_notes WHERE trade_id = 'T-1062';
