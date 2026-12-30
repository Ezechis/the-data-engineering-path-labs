-- One dollar and one euro, in naira, on each day.
SELECT day, central AS rate, currency
FROM dollar_rates
WHERE currency IN ('US DOLLAR', 'EURO')
