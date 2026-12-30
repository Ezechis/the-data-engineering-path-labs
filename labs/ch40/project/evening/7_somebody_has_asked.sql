-- For every line that was put aside, somebody has asked the exchange within a week. The answers are in docs/put-aside.csv.
-- if not: say so
SELECT 'line ' || a.line_no || ' of ' || a.day || ' has been aside for ' || ($evening - a.day) || ' days' AS what
FROM aside AS a
LEFT JOIN answered AS w USING (day, line_no)
WHERE w.answer IS NULL
  AND $evening - a.day > 7
ORDER BY a.day, a.line_no
