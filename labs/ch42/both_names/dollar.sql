-- One dollar, in naira, on each day. The column "rate" is the old name, and goes away on 31 March 2027.
SELECT day, central AS naira_per_dollar, central AS rate
FROM dollar_rates
WHERE currency = 'US DOLLAR'
