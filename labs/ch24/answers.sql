-- Question 1: the shares that nobody traded on the 16th, and their last known price
SELECT symbol, previous AS last_known
FROM prices
WHERE day = '2026-03-16' AND close IS NULL
ORDER BY symbol;

-- Question 2: the whole value of the day, in naira
SELECT sum(value_ngn) AS naira
FROM prices
WHERE day = '2026-03-16';

-- Question 3: nine o'clock in London, on a wall in Lagos
SELECT TIMESTAMP '2026-07-01 09:00' AT TIME ZONE 'Europe/London' AT TIME ZONE 'Africa/Lagos' AS july,
       TIMESTAMP '2026-12-01 09:00' AT TIME ZONE 'Europe/London' AT TIME ZONE 'Africa/Lagos' AS december;
