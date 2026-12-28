-- Fill the tables. Clients, companies, branches and trades first, because the others point at them.
COPY clients FROM 'data/clients.csv' (HEADER);
COPY securities FROM 'data/securities.csv' (HEADER);
COPY trades FROM 'data/trades.csv' (HEADER);
COPY branches FROM 'data/branches.csv' (HEADER);
COPY trade_branch FROM 'data/trade_branch.csv' (HEADER);
COPY contract_notes FROM 'data/contract_notes.csv' (HEADER);
COPY opening_holdings FROM 'data/opening_holdings.csv' (HEADER);
COPY month_ends FROM 'data/month_ends.csv' (HEADER);
COPY public_holidays FROM 'data/public_holidays.csv' (HEADER);
COPY settlements FROM 'data/settlements.csv' (HEADER);
COPY visits FROM 'data/visits.csv' (HEADER);
