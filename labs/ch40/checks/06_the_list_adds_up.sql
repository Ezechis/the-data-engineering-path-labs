-- about: The deals of all companies add up to the total that the exchange has sent by itself
-- looks at: another source
-- if not: hold back
WITH once AS (SELECT DISTINCT symbol, deals FROM came WHERE day = $day)
SELECT NULL AS symbol,
       sum(once.deals) || ' deals, and the exchange says ' || any_value(t.deals) AS what
FROM once, totals AS t
WHERE t.day = $day
HAVING sum(once.deals) <> any_value(t.deals)
