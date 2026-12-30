-- The same 13 days once more. How many messages are left after each of three changes?
CREATE OR REPLACE TEMP TABLE useful AS                       -- 1. Two of the rules ask nobody to do anything
FROM messages WHERE about NOT IN ('fewer trades', 'slower');

WITH before AS (
    SELECT *, moment - lag(moment) OVER (PARTITION BY about ORDER BY moment) AS pause FROM useful
),
awake AS (                                                   -- from ten in the evening to six nobody looks
    SELECT *, CAST(moment AS TIME) = '06:00' AND pause <= INTERVAL 8 HOUR AS over_night FROM before
)
SELECT 'as they were sent' AS messages, count(*) AS many FROM messages
UNION ALL
SELECT 'without the two rules that ask for nothing', count(*) FROM useful
UNION ALL
SELECT 'only when a trouble is new', count(*) FROM awake WHERE pause IS NULL OR (pause > INTERVAL 30 MINUTE AND NOT over_night)
UNION ALL
SELECT 'a trouble is over only after a whole day', count(*) FROM awake WHERE pause IS NULL OR pause > INTERVAL 1 DAY;
