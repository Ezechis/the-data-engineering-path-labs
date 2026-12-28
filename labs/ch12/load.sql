-- Fill the tables from the three files. Clients and companies first, because trades point at them.
COPY clients FROM 'data/clients.csv' (HEADER);
COPY securities FROM 'data/securities.csv' (HEADER);
COPY trades FROM 'data/trades.csv' (HEADER);
