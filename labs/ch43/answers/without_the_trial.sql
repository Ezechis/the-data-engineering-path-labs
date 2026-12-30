-- What would March have cost up to now, without the computer for the trial, and without the forty?
-- From the 4th to the 31st are 28 days, and 26 and a third of them are over.
SELECT printf('%.2f', sum(dollars)) AS dollars, printf('%.2f', sum(dollars) * 28 / 26.33) AS whole_month
FROM 'in/meter.csv'
WHERE bought_for IS NOT NULL;
