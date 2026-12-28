-- How does the list in raw/ differ from what is here? Look before you run refresh.sh.
-- 'gone' is here and no longer on the list. refresh.sh leaves it, and a person decides.
WITH list AS (
    SELECT id, ratedate AS rate_date, currency, centralrate AS central
    FROM read_json('raw/cbn_history.json', columns = {
        id: 'INTEGER', ratedate: 'DATE', currency: 'VARCHAR', centralrate: 'DECIMAL(12,4)'
    })
)
SELECT coalesce(l.id, p.id) AS id, coalesce(l.rate_date, p.rate_date) AS rate_date,
       coalesce(l.currency, p.currency) AS currency, p.central AS here, l.central AS on_the_list,
       CASE WHEN p.id IS NULL THEN 'new' WHEN l.id IS NULL THEN 'gone' ELSE 'corrected' END AS what
FROM list AS l
FULL JOIN published AS p ON p.id = l.id
WHERE p.id IS NULL OR l.id IS NULL OR p.central <> l.central
ORDER BY rate_date DESC, id;
