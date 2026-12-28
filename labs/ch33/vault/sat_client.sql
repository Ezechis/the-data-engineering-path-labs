-- table: sat_client
-- one row is: client_no, true_from
-- never blank: name, city
-- points at: client_no in hub_client
SELECT client_no, valid_from AS true_from, name, city, risk_profile FROM client_history
UNION ALL
SELECT client_no, DATE '2026-03-02', name, city, NULL FROM smaller_firm_clients
