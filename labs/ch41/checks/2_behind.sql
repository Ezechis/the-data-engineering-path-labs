-- about: The letters are leaving more slowly than they are written
-- tell: in the morning
-- who minds: clients who wait for a letter, and ask at the front desk
-- page: pages/behind.md
WITH waiting AS (
    SELECT count(*) AS letters, min(written_at) AS oldest
    FROM letters
    WHERE written_at <= $now - INTERVAL 30 MINUTE           -- what is written now may still leave tonight
      AND (sent_at IS NULL OR sent_at > $now)
)
SELECT 'letters' AS name, printf('%d are waiting, and the oldest since %s', letters, strftime(oldest, '%a %-d %b, %H:%M')) AS what
FROM waiting
WHERE letters > 30
