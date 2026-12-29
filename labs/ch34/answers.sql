-- One way to answer the first question. Ask no database in particular: duckdb < answers.sql reads the files in raw/.
-- Question 1:
WITH came AS (
    SELECT trade_id, quantity, changed_at, parse_filename(filename) AS answer
    FROM read_csv('raw/office_trades/*/*/*.csv', filename = true)
)
SELECT trade_id, quantity, changed_at, answer
FROM came
WHERE trade_id IN (SELECT trade_id FROM came GROUP BY trade_id HAVING count(DISTINCT quantity) > 1)
ORDER BY trade_id, changed_at, answer;
