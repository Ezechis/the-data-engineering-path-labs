-- about: There is room on the disk
-- tell: in the morning
-- who minds: nobody yet. Everybody, when it is full
-- page: pages/disk.md
SELECT 'the disk' AS name, printf('%.1f per cent full', per_cent) AS what
FROM disk
WHERE seen_at = (SELECT max(seen_at) FROM disk WHERE seen_at <= $now)
  AND per_cent > 80
