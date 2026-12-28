-- Mistake 2. Every table has its key, and the trades do not say what they point at.
CREATE TABLE clients (
    client_no VARCHAR PRIMARY KEY, name VARCHAR NOT NULL, city VARCHAR NOT NULL,
    risk_profile INTEGER NOT NULL
);
CREATE TABLE securities (symbol VARCHAR PRIMARY KEY, company VARCHAR NOT NULL, sector VARCHAR);
CREATE TABLE trades (
    trade_id VARCHAR PRIMARY KEY, trade_date DATE NOT NULL, client_no VARCHAR NOT NULL,
    symbol VARCHAR NOT NULL, side VARCHAR NOT NULL, quantity INTEGER NOT NULL,
    price_ngn DECIMAL(10,2) NOT NULL
);
COPY clients FROM 'data/clients.csv' (HEADER);
COPY securities FROM 'data/securities.csv' (HEADER);
COPY trades FROM 'data/trades.csv' (HEADER);
