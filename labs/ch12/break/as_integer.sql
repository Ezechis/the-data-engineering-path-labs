-- Mistake 3. The client's number is kept as a number.
CREATE TABLE clients (
    client_no INTEGER PRIMARY KEY, name VARCHAR NOT NULL, city VARCHAR NOT NULL,
    risk_profile INTEGER NOT NULL
);
COPY clients FROM 'data/clients.csv' (HEADER);
