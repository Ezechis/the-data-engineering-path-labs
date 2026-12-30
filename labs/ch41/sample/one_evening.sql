-- One evening, step by step. One # is four minutes.
SELECT step, strftime(began_at, '%H:%M') AS began, strftime(ended_at, '%H:%M') AS ended,
       repeat(' ', CAST(date_diff('minute', min(began_at) OVER (), began_at) / 4 AS INT))
       || repeat('#', greatest(1, CAST(date_diff('minute', began_at, ended_at) / 4 AS INT))) AS picture
FROM runs WHERE evening = '2027-02-12' ORDER BY began_at;
