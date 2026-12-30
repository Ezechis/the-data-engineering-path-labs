-- about: What this list calls "before" is what the last list called "close"
-- looks at: many lists
-- if not: say so
SELECT today.symbol, 'closed at ' || last.close || ' in the last list, and today''s says ' || today.before AS what
FROM came AS today
JOIN came AS last ON last.symbol = today.symbol
WHERE today.day = $day
  AND last.day = (SELECT max(day) FROM came WHERE day < $day)
  AND last.close <> today.before
