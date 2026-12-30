-- Where is every row that came?
SELECT coalesce(outcome, 'all evenings') AS outcome, count(*) AS evenings, sum(came) AS came,
       sum(let_in) AS let_in, sum(aside) AS aside,
       sum(CASE WHEN outcome = 'held back' THEN came ELSE 0 END) AS held_back,
       sum(came) - sum(let_in) - sum(aside)
           - sum(CASE WHEN outcome = 'held back' THEN came ELSE 0 END) AS lost,
       sum(by_hand) AS by_hand
FROM evenings
GROUP BY ROLLUP (evenings.outcome)
ORDER BY evenings.outcome NULLS LAST;
