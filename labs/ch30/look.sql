-- Step 1: the notes of one trade
SELECT note_no, trade_id, sent_on, commission_ngn
FROM contract_notes
WHERE trade_id = 'T-1062'
ORDER BY note_no;

-- Step 2: what the doubles would have cost Kano, or won for it
SELECT branch, count(*) AS trades, sum(naira) AS naira, sum(commission_ngn) AS commission
FROM trade_report
WHERE branch = 'Kano'
GROUP BY branch;

-- Step 3: is anything missing, and does the money agree?
SELECT count(*) AS trades,
       sum(naira) = (SELECT sum(quantity * price_ngn) FROM trades) AS naira_agree,
       count(*) - count(commission_ngn) AS without_a_note
FROM trade_report;

-- Step 4: which trades have no note?
SELECT trade_id, trade_date, branch, client, naira
FROM trade_report
WHERE commission_ngn IS NULL
ORDER BY trade_id;

-- Step 5: the question, asked of one table
SELECT branch, sum(commission_ngn) AS commission, count(*) AS trades,
       sum(naira) AS naira, count(DISTINCT client_no) AS clients
FROM trade_report
GROUP BY branch
ORDER BY commission DESC;

-- Step 6: and with which clients?
SELECT branch, client_no, client, sum(commission_ngn) AS commission,
       round(100 * sum(commission_ngn) / sum(sum(commission_ngn)) OVER (PARTITION BY branch), 1) AS percent
FROM trade_report
WHERE branch IN ('Lagos', 'Kano')
GROUP BY branch, client_no, client
ORDER BY branch DESC, commission DESC;

-- Step 7: could the two missing notes change the order? Suppose the most that a branch ever takes, 1 percent
SELECT branch, sum(commission_ngn) AS commission,
       sum(commission_ngn) + sum(naira) FILTER (commission_ngn IS NULL) / 100 AS at_most
FROM trade_report
WHERE branch = 'Kano'
GROUP BY branch;
