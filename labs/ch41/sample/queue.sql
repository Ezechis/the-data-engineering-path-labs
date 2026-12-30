-- How many letters were still waiting when the machine stopped, each evening?
WITH evenings AS (
    SELECT DISTINCT evening FROM runs
)
SELECT evening,
       (SELECT count(*) FROM letters WHERE CAST(written_at AS DATE) = evening) AS written,
       (SELECT count(*) FROM letters WHERE CAST(sent_at AS DATE) = evening) AS sent,
       (SELECT count(*) FROM letters WHERE CAST(written_at AS DATE) <= evening AND (sent_at IS NULL OR CAST(sent_at AS DATE) > evening)) AS waiting
FROM evenings
WHERE evening >= '2027-01-25'
ORDER BY evening;
