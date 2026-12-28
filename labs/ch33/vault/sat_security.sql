-- table: sat_security
-- one row is: symbol, true_from
-- points at: symbol in hub_security
SELECT symbol, DATE '2026-01-01' AS true_from, company, sector FROM securities
