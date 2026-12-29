BEGIN;
DELETE FROM visits_by_day WHERE day = $day;
INSERT INTO visits_by_day
SELECT CAST(came_at AS DATE), why, count(*)
FROM visits
WHERE CAST(came_at AS DATE) = $day
GROUP BY ALL;
COMMIT;
