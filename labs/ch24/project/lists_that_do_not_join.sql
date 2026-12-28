-- Where does a price list not begin where the one before it ended? For a person to look at.
WITH beside AS (
    SELECT day, symbol, previous,
           lag(day) OVER days AS day_before,
           lag(coalesce(close, previous)) OVER days AS ended_at
    FROM prices
    WINDOW days AS (PARTITION BY symbol ORDER BY day)
)
SELECT symbol, day_before, ended_at, day, previous AS begins_at
FROM beside
WHERE previous <> ended_at
ORDER BY day, symbol;
