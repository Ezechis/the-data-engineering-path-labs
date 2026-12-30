-- One dollar, in naira, on each day.
SELECT day, central AS naira_per_dollar
FROM dollar_rates
WHERE currency = 'US DOLLAR'
