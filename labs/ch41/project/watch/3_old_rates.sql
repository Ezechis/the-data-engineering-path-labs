-- about: The rates of a day are in by the evening
-- tell: in the morning
-- who minds: whoever reads a report in dollars. Its last days are missing
-- page: The rates are old
WITH newest AS (
    SELECT max(rate_date) AS day FROM published WHERE currency = 'US DOLLAR' AND rate_date <= $evening
)
SELECT 'the dollar' AS name,
       printf('the newest rate is of %s. That is %d days, and 5 are allowed',
              strftime(day, '%A, %-d %B %Y'), $evening - day) AS what
FROM newest
WHERE $evening - day > 5
