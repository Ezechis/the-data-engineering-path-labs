-- What did each hour of April cost, if one pays by what is read? (The free terabyte is left out, so that every hour counts the same.)
COPY (
    SELECT hour, coalesce(sum(greatest(gigabytes, 0.01)) FILTER (who IS NOT NULL) / 1024 * 6.25, 0)::DECIMAL(9, 4) AS dollars
    FROM generate_series(TIMESTAMP '2027-04-01', TIMESTAMP '2027-04-30 23:00', INTERVAL 1 hour) AS clock(hour)
    LEFT JOIN 'in/april.csv' AS asked ON date_trunc('hour', asked.moment) = clock.hour
    GROUP BY hour ORDER BY hour
) TO 'in/april_hours.csv';
