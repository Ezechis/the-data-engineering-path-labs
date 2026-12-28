-- One way to answer the questions of Lab 17, Part B.

-- Question 1: how many orders came on each day in Lagos, from 29 January on?
SELECT day, count(*) AS orders
FROM orders_lagos
WHERE day >= '2026-01-29'
GROUP BY day
ORDER BY day;

-- Question 2: how long was it since the order before?
SELECT order_id, placed_at, placed_at - lag(placed_at) OVER (ORDER BY placed_at) AS since_the_last
FROM orders
WHERE placed_at >= '2026-01-29'
ORDER BY placed_at;

-- Question 3: a number out of a piece of text
SELECT CAST(replace(replace('₦1,250,000.50', '₦', ''), ',', '') AS DECIMAL(12,2)) AS amount;
