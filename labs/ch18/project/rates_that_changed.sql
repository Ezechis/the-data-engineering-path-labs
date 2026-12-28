-- How does the list in raw/ differ from what is here? One row is one difference. Look before you run refresh.sh.
-- 'gone' is here and no longer on the list. refresh.sh leaves it, and a person decides.
WITH list AS (
    SELECT id, ratedate AS rate_date, currency, buyingrate AS buying, centralrate AS central, sellingrate AS selling
    FROM read_json('raw/cbn_history.json', columns = {
        id: 'INTEGER', ratedate: 'DATE', currency: 'VARCHAR',
        buyingrate: 'DECIMAL(12,4)', centralrate: 'DECIMAL(12,4)', sellingrate: 'DECIMAL(12,4)'
    })
),
-- For a rate that is in both, five lines: one for each thing that a list can correct.
differences AS (
    SELECT p.id, f.field, f.here, f.on_the_list
    FROM published AS p
    JOIN list AS l ON l.id = p.id
    CROSS JOIN LATERAL (VALUES
        ('rate_date', CAST(p.rate_date AS VARCHAR), CAST(l.rate_date AS VARCHAR)),
        ('currency',  p.currency,                   l.currency),
        ('buying',    CAST(p.buying AS VARCHAR),    CAST(l.buying AS VARCHAR)),
        ('central',   CAST(p.central AS VARCHAR),   CAST(l.central AS VARCHAR)),
        ('selling',   CAST(p.selling AS VARCHAR),   CAST(l.selling AS VARCHAR))
    ) AS f(field, here, on_the_list)
    WHERE f.here IS DISTINCT FROM f.on_the_list
)
SELECT id, 'corrected' AS what, field, here, on_the_list FROM differences
UNION ALL
SELECT id, 'gone', 'all', concat_ws(' ', rate_date, currency, central), NULL
FROM published WHERE id NOT IN (SELECT id FROM list)
UNION ALL
SELECT id, 'new', 'all', NULL, concat_ws(' ', rate_date, currency, central)
FROM list WHERE id NOT IN (SELECT id FROM published)
ORDER BY what, id, field;
