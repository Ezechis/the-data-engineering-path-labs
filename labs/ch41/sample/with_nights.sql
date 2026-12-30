-- about: Nothing has come from a branch for five hours
-- tell: now
-- who minds: its clients. They get no letter, and nobody has their trades
-- page: pages/quiet.md
SELECT branch, printf('nothing since %s', strftime(max(arrived_at), '%a %-d %b, %H:%M')) AS what
FROM lines
WHERE arrived_at <= $now
GROUP BY branch
HAVING max(arrived_at) < $now - INTERVAL 5 HOUR
