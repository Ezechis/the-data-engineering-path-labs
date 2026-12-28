-- table: sat_note
-- one row is: trade_id, note_no
-- points at: trade_id in hub_trade
-- adds up: commission_ngn = SELECT sum(commission_ngn) FROM contract_notes
SELECT trade_id, note_no, sent_on, commission_ngn FROM contract_notes
