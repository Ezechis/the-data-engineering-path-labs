-- Which companies are not in financial services? One row is a company.
SELECT symbol FROM securities
WHERE sector <> 'Financial services'
ORDER BY symbol;
