-- 150 dollars were meant for March. When did which warning go out?
-- "spent": so much is gone. It is asked from 11 March on, when there were seven days to look back on. "ahead": if it goes on as in the last seven days, all of it will be gone before the month ends.
WITH hours AS (
    SELECT hour, sum(sum(dollars)) OVER (ORDER BY hour) AS spent,
           sum(sum(dollars)) OVER (ORDER BY hour RANGE BETWEEN INTERVAL 7 DAYS PRECEDING AND CURRENT ROW) / 7 AS a_day
    FROM 'in/meter.csv' GROUP BY hour
), looked AS (
    SELECT hour, spent, spent + a_day * date_diff('hour', hour, TIMESTAMP '2027-04-01') / 24 AS ahead
    FROM hours WHERE hour >= TIMESTAMP '2027-03-11'
), lines(said, part, kind) AS (
    VALUES ('half of it is spent', 0.5, 'spent'), ('four fifths are spent', 0.8, 'spent'),
           ('all of it is spent', 1.0, 'spent'), ('it will not be enough', 1.0, 'ahead')
)
SELECT strftime(min(hour), '%a %-d %b, %H:%M') AS rang, said,
       printf('%.2f', arg_min(spent, hour)) AS spent, printf('%.2f', arg_min(ahead, hour)) AS month_ahead
FROM looked JOIN lines ON 150 * part <= CASE kind WHEN 'spent' THEN spent ELSE ahead END
GROUP BY said
ORDER BY min(hour);
