-- Fill the tables. Clients and companies first, because the others point at them.
COPY clients FROM 'data/clients.csv' (HEADER);
COPY securities FROM 'data/securities.csv' (HEADER);
COPY trades FROM 'data/trades.csv' (HEADER);
COPY orders FROM 'data/orders.csv' (HEADER);
COPY client_emails FROM 'data/client_emails.csv' (HEADER);
COPY fx_rate FROM 'data/rates.csv' (HEADER);
