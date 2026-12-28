-- Step 1: the changes of the quiet day, as they came
SELECT * FROM 'data/quiet_day.csv';

-- Step 2: a dash as a zero, and a dash as nothing
SELECT count(*) AS shares,
       round(avg(CASE WHEN change_percent = '-' THEN 0
                      ELSE CAST(change_percent AS DECIMAL(6,2)) END), 2) AS dash_is_zero,
       round(avg(CASE WHEN change_percent <> '-'
                      THEN CAST(change_percent AS DECIMAL(6,2)) END), 2) AS dash_is_nothing
FROM 'data/quiet_day.csv';

-- Step 3: how many people are these?
SELECT came_from, name, length(name) AS characters, strlen(name) AS bytes
FROM 'data/names.csv';

-- Step 4: a key for matching, beside the name as it came
SELECT came_from, name,
       lower(regexp_replace(nfc_normalize(name), ' +', ' ', 'g')) AS match_key
FROM 'data/names.csv';

-- Step 5: and how many people are they now?
SELECT count(DISTINCT name) AS as_written,
       count(DISTINCT lower(regexp_replace(nfc_normalize(name), ' +', ' ', 'g'))) AS by_key
FROM 'data/names.csv';

-- Step 6: a box that is too small says so
SELECT CAST(21000000.00 * 100 AS INTEGER) AS fits, CAST(22000000.00 * 100 AS INTEGER) AS does_not;

-- Step 7: two boxes that are too small and say nothing
SELECT CAST(CAST(2026012500004127301 AS DOUBLE) AS BIGINT) AS order_number,
       CAST('1548.20567' AS DECIMAL(12,4)) AS rate;

-- Step 8: one day, written in four other ways
SELECT CAST(strptime('30/01/2026', '%d/%m/%Y') AS DATE) AS in_words,
       CAST(strptime('20260130', '%Y%m%d') AS DATE) AS eight_figures,
       DATE '1899-12-30' + 46052 AS from_a_spreadsheet,
       to_timestamp(1769727600) AT TIME ZONE 'Africa/Lagos' AS from_a_computer;

-- Step 9: the hour that London has twice
SELECT TIMESTAMP '2026-10-25 01:30' AT TIME ZONE 'Europe/London' AT TIME ZONE 'UTC' AS october,
       TIMESTAMP '2026-03-29 01:30' AT TIME ZONE 'Europe/London' AT TIME ZONE 'UTC' AS march;

-- Step 10: what was said, about which month, and when
CREATE TABLE said (
    about         DATE,
    percent       DECIMAL(6,2),
    published_on  DATE,
    fetched_on    DATE NOT NULL,
    said_in       VARCHAR,
    PRIMARY KEY (about, fetched_on)
);
INSERT INTO said VALUES
    ('2025-01-01', 24.48, '2025-02-20', '2026-12-23', 'a statement of the Central Bank'),
    ('2025-01-01', 27.61, NULL, '2026-12-26', 'the list on its website');
SELECT * FROM said ORDER BY fetched_on;

-- Step 11: which figure could somebody have used on 1 March 2025?
SELECT about, percent, published_on
FROM said
WHERE published_on <= '2025-03-01';

-- Step 12: the quiet day once more, from the table
SELECT day, count(*) AS shares, count(close) AS traded, round(avg(change_percent), 2) AS average
FROM prices
GROUP BY day
ORDER BY day;

-- Step 13: who was there yesterday, and is not today?
SELECT symbol FROM prices WHERE day = '2026-03-16'
EXCEPT
SELECT symbol FROM prices WHERE day = '2026-03-17';

-- Step 14: does today's list begin where yesterday's ended?
SELECT t.symbol, coalesce(y.close, y.previous) AS ended_at, t.previous AS begins_at
FROM prices AS t
JOIN prices AS y ON y.symbol = t.symbol AND y.day = '2026-03-16'
WHERE t.day = '2026-03-17'
  AND t.previous <> coalesce(y.close, y.previous);

-- Step 15: the first four of a name
SELECT came_from, left(name, 4) AS four_characters, left_grapheme(name, 4) AS four_letters,
       length_grapheme(name) AS letters
FROM 'data/names.csv'
WHERE came_from IN ('web form', 'phone');
