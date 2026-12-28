-- Which branch earned most, and how? One row is a branch. The app has a row of its own, and it is no branch.
-- without_a_note counts the trades that the commission leaves out, because their note has not been sent yet.
SELECT branch, sum(commission_ngn) AS commission_ngn, count(*) AS trades, sum(naira) AS naira,
       count(DISTINCT client_no) AS clients, count(*) - count(commission_ngn) AS without_a_note
FROM trade_report
GROUP BY branch
ORDER BY commission_ngn DESC;
