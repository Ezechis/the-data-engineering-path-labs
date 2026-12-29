-- One row for each day: how many of its trades came by the app? This is Chiamaka's page.
SELECT day,
       count(*) AS trades,
       count(*) FILTER (branch = 'The app') AS by_app
FROM {{ ref('sales_lines') }}
GROUP BY day
