-- Which rates does the Central Bank's list have twice, with two different values? For a person to look at.
SELECT rate_date, currency, count(*) AS times, min(central) AS lowest, max(central) AS highest
FROM published
GROUP BY rate_date, currency
HAVING min(central) <> max(central)
ORDER BY rate_date DESC, currency;
