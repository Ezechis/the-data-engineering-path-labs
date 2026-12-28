-- Fill the tables. Clients (the newest list), companies, branches and trades first, because the others point at them.
COPY clients FROM 'data/clients/2026-10-01.csv' (HEADER);
COPY securities FROM 'data/securities.csv' (HEADER);
COPY trades FROM 'data/trades.csv' (HEADER);
COPY branches FROM 'data/branches.csv' (HEADER);
COPY trade_branch FROM 'data/trade_branch.csv' (HEADER);
COPY contract_notes FROM 'data/contract_notes.csv' (HEADER);
COPY opening_holdings FROM 'data/opening_holdings.csv' (HEADER);
COPY month_ends FROM 'data/month_ends.csv' (HEADER);
COPY public_holidays FROM 'data/public_holidays.csv' (HEADER);
COPY slips FROM 'data/slips.csv' (HEADER);
COPY smaller_firm_clients FROM 'data/smaller_firm_clients.csv' (HEADER);
COPY same_person FROM 'data/same_person.csv' (HEADER);
INSERT INTO client_lists
SELECT CAST(parse_filename(filename, true) AS DATE), client_no, name, city, risk_profile
FROM read_csv('data/clients/*.csv', all_varchar = true, filename = true);
