-- Every share of the last list is in this one. A share that nobody dealt in may be missing, so it is only said.
-- if not: say so
SELECT symbol || ' was in the last list, and is not in this one' AS what
FROM market
WHERE day = (SELECT max(day) FROM market WHERE day < $evening)
  AND EXISTS (SELECT 1 FROM market WHERE day = $evening)
  AND symbol NOT IN (SELECT symbol FROM market WHERE day = $evening)
ORDER BY symbol
