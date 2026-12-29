-- What has come since the newest visit that we have?
SELECT visit_no, came_at, why FROM visits WHERE came_at > $mark
