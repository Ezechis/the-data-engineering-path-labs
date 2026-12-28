-- How does the newest list differ from what is here? Let src/agree.py write work/cbn_history.parquet first.
-- 'gone' is here and no longer on the list. refresh.sh leaves it, and a person decides.
SELECT coalesce(l.id, p.id) AS id, coalesce(l.ratedate, p.rate_date) AS rate_date,
       coalesce(l.currency, p.currency) AS currency, p.central AS here, l.centralrate AS on_the_list,
       CASE WHEN p.id IS NULL THEN 'new' WHEN l.id IS NULL THEN 'gone' ELSE 'corrected' END AS what
FROM 'work/cbn_history.parquet' AS l
FULL JOIN published AS p ON p.id = l.id
WHERE p.id IS NULL OR l.id IS NULL OR p.central <> l.centralrate
ORDER BY rate_date DESC, id;
