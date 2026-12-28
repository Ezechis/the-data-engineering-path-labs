-- Rates that are far from the one before and from the one after. For a person to look at.
WITH beside AS (
    SELECT rate_date, currency, central,
           lag(central) OVER days AS before,
           lead(central) OVER days AS after
    FROM rate_once
    WINDOW days AS (PARTITION BY currency ORDER BY rate_date)
)
SELECT rate_date, currency, before, central, after
FROM beside
WHERE (central > 1.5 * before AND central > 1.5 * after)
   OR (central < before / 1.5 AND central < after / 1.5)
ORDER BY rate_date DESC, currency;
