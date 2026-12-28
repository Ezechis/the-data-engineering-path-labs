-- The real rates of January 2026, out of the long list that src/cbn_history.py keeps in raw/.
INSERT INTO fx_rate
SELECT ratedate, currency, buyingrate, centralrate, sellingrate
FROM read_json('raw/cbn_history.json', columns = {
    ratedate: 'DATE', currency: 'VARCHAR',
    buyingrate: 'DECIMAL(12,4)', centralrate: 'DECIMAL(12,4)', sellingrate: 'DECIMAL(12,4)'
})
WHERE ratedate BETWEEN '2026-01-01' AND '2026-01-31';
