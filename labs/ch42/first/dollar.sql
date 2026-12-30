-- One dollar, in naira, on each day.
SELECT day, central AS rate
FROM dollar_rates
WHERE currency = 'US DOLLAR'
