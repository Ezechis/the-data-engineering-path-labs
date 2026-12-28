-- Fill the tables. Clients, companies and trades first, because the others point at them.
COPY clients FROM 'data/clients.csv' (HEADER);
COPY securities FROM 'data/securities.csv' (HEADER);
COPY trades FROM 'data/trades.csv' (HEADER);
COPY branches FROM 'data/branches.csv' (HEADER);
COPY trade_branch FROM 'data/trade_branch.csv' (HEADER);
COPY contract_notes FROM 'data/contract_notes.csv' (HEADER);
COPY dollar_rate FROM 'data/rates.csv' (HEADER);
