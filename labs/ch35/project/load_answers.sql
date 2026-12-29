-- make_db.sh makes the trades from every answer that has come, so all of them are in.
INSERT INTO answers_in
SELECT file FROM 'raw/arrived.csv' WHERE source IN ('office_trades', 'office_numbers');
