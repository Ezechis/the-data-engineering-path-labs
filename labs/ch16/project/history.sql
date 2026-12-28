-- The whole of the long list that src/cbn_history.py keeps in raw/.
INSERT INTO published
SELECT id, ratedate, currency, buyingrate, centralrate, sellingrate
FROM read_json('raw/cbn_history.json', columns = {
    id: 'INTEGER', ratedate: 'DATE', currency: 'VARCHAR',
    buyingrate: 'DECIMAL(12,4)', centralrate: 'DECIMAL(12,4)', sellingrate: 'DECIMAL(12,4)'
});

-- The month of the trades, for the reports. Each rate is there once.
INSERT INTO fx_rate
SELECT rate_date, currency, buying, central, selling
FROM rate_once
WHERE rate_date BETWEEN '2026-01-01' AND '2026-01-31';
