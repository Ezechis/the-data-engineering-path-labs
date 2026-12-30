-- Nobody has two numbers. The same name in the same city may still be two people, so a person has to look.
-- if not: say so
SELECT client || ', ' || city || ': ' || string_agg(client_no, ' and ' ORDER BY client_no) AS what
FROM dim_client
WHERE is_newest AND valid_from <= $evening AND city IS NOT NULL
GROUP BY client, city
HAVING count(*) > 1
ORDER BY client, city
