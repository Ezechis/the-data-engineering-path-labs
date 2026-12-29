-- One row for each day: the page that the head of sales opens in the morning.
SELECT day, count(*) AS trades, sum(naira) AS naira
FROM {{ ref('sales_lines') }}
GROUP BY day
