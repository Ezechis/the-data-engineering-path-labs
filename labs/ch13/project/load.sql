-- Fill the project's tables. Clients and companies first, because the others point at them.
COPY clients FROM 'raw/brokerage/clients.csv' (HEADER);
COPY securities FROM 'raw/brokerage/securities.csv' (HEADER);
COPY trades FROM 'raw/brokerage/trades.csv' (HEADER);
COPY orders FROM 'raw/brokerage/orders.csv' (HEADER);

-- Every real day that you have fetched. The 2 keeps out cbn_sample.csv, whose rates are invented.
COPY fx_rate FROM 'work/cbn_2*.csv' (HEADER);
