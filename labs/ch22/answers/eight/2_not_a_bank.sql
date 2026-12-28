-- Which companies are not in financial services? One row is a company.
SELECT symbol FROM securities
WHERE sector IS DISTINCT FROM 'Financial services'
ORDER BY symbol;
