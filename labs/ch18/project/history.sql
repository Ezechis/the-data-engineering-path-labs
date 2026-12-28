-- Take the Central Bank's list from raw/ into the database.
-- It works on a new database and on one that is full, and you may run it as often as you like.
BEGIN;

-- Every rate of the list. If a rate is here already, what the list says now takes its place.
INSERT INTO published
SELECT id, ratedate, currency, buyingrate, centralrate, sellingrate
FROM read_json('raw/cbn_history.json', columns = {
    id: 'INTEGER', ratedate: 'DATE', currency: 'VARCHAR',
    buyingrate: 'DECIMAL(12,4)', centralrate: 'DECIMAL(12,4)', sellingrate: 'DECIMAL(12,4)'
})
ON CONFLICT (id) DO UPDATE
SET rate_date = excluded.rate_date, currency = excluded.currency,
    buying = excluded.buying, central = excluded.central, selling = excluded.selling;

-- The month of the trades, for the reports. The whole month again, because a correction
-- can also take a rate away: two that disagree are both left out of rate_once.
DELETE FROM fx_rate WHERE rate_date >= '2026-01-01' AND rate_date < '2026-02-01';
INSERT INTO fx_rate
SELECT rate_date, currency, buying, central, selling
FROM rate_once
WHERE rate_date >= '2026-01-01' AND rate_date < '2026-02-01';

COMMIT;
