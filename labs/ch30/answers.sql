-- Question 1: how long does a contract note take?
SELECT n.sent_on - t.trade_date AS days, count(*) AS notes
FROM contract_notes AS n
JOIN trades AS t ON t.trade_id = n.trade_id
GROUP BY days
ORDER BY days;

-- Question 2: commission by the first note of each trade, and by the last
WITH numbered AS (
    SELECT trade_id, commission_ngn,
           row_number() OVER (PARTITION BY trade_id ORDER BY note_no) AS from_the_first,
           row_number() OVER (PARTITION BY trade_id ORDER BY note_no DESC) AS from_the_last
    FROM contract_notes
)
SELECT r.branch,
       sum(n.commission_ngn) FILTER (n.from_the_first = 1) AS first_note,
       sum(n.commission_ngn) FILTER (n.from_the_last = 1) AS last_note
FROM trade_report AS r
JOIN numbered AS n ON n.trade_id = r.trade_id
WHERE r.branch IN ('Lagos', 'Kano')
GROUP BY r.branch
ORDER BY r.branch;

-- Question 3: one row is one client and one month
CREATE OR REPLACE TABLE client_months AS
SELECT client_no, CAST(date_trunc('month', trade_date) AS DATE) AS month,
       count(*) AS trades, sum(naira) AS naira
FROM trade_report
GROUP BY ALL;
