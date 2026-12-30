-- The exchange's list of this evening has been added up.
-- if not: hold back
SELECT 'there are no totals of the exchange' AS what
WHERE NOT EXISTS (SELECT 1 FROM market WHERE day = $evening)
