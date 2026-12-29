-- Whatever came after the newest visit that we have, and one day more.
-- Mrs Akpan types in the paper by nine the next morning, so nothing is written down later than that.
SELECT visit_no, came_at, why FROM visits WHERE came_at > $mark - INTERVAL 1 DAY
