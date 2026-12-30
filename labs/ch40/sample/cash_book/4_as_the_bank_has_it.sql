-- about: The money of a day is what was paid in at the bank
-- looks at: another source
-- if not: hold back
SELECT p.day, coalesce(sum(m.naira), 0) || ' in the book, and ' || p.naira || ' at the bank' AS what
FROM paid_in AS p
LEFT JOIN mine AS m ON m.day = p.day
GROUP BY p.day, p.naira
HAVING coalesce(sum(m.naira), 0) <> p.naira
