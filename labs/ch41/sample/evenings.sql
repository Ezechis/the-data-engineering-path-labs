-- When was the page there, and how long did the longest step take?
SELECT evening, strftime(max(ended_at), '%H:%M') AS page_there,
       max_by(step, ended_at - began_at) AS longest_step,
       round(epoch(max(ended_at - began_at)) / 60) AS minutes,
       bool_and(result = 'good') AS all_good
FROM runs
WHERE evening >= '2027-02-01'
GROUP BY evening ORDER BY evening;
