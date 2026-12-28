-- Step 1: January by city, as it was reported on 2 February
SELECT c.city, count(*) AS trades, sum(t.quantity * t.price_ngn) AS naira
FROM trades AS t
JOIN client_lists AS c ON c.client_no = t.client_no
WHERE t.trade_date < DATE '2026-02-01' AND c.list_day = DATE '2026-02-02'
GROUP BY c.city
ORDER BY c.city;

-- Step 2: January by city, with the list of 1 April
SELECT c.city, count(*) AS trades, sum(t.quantity * t.price_ngn) AS naira
FROM trades AS t
JOIN client_lists AS c ON c.client_no = t.client_no
WHERE t.trade_date < DATE '2026-02-01' AND c.list_day = DATE '2026-04-01'
GROUP BY c.city
ORDER BY c.city;

-- Step 3: three clients in the history
SELECT client_key, client_no, client, city, valid_from, valid_until
FROM dim_client
WHERE client_no IN ('0004127', '0020981', '0047720')
ORDER BY client_key;

-- Step 4: which line belongs to which trade?
SELECT t.trade_id, t.trade_date, c.client_key, c.city, c.valid_from, c.valid_until
FROM trades AS t
JOIN dim_client AS c
  ON c.client_no = t.client_no
 AND t.trade_date >= c.valid_from
 AND t.trade_date < c.valid_until
WHERE t.client_no = '0004127' AND t.trade_date BETWEEN DATE '2026-02-15' AND DATE '2026-04-02'
ORDER BY t.trade_id;

-- Step 5: January by city, out of the star
SELECT c.city, count(*) AS trades, sum(f.naira) AS naira
FROM fact_trades AS f
JOIN dim_client AS c ON c.client_key = f.client_key
WHERE f.day < DATE '2026-02-01'
GROUP BY c.city
ORDER BY c.city;

-- Step 6: Adaeze's trades, by city
SELECT c.city, count(*) AS trades, sum(f.naira) AS naira
FROM fact_trades AS f
JOIN dim_client AS c ON c.client_key = f.client_key
WHERE c.client_no = '0004127'
GROUP BY c.city
ORDER BY c.city DESC;

-- Step 7: how many clients did the firm have at the end of March?
SELECT count(*) AS clients
FROM dim_client
WHERE DATE '2026-03-31' >= valid_from AND DATE '2026-03-31' < valid_until;

-- Step 8: the year by city, as it was and as it is
WITH as_it_was AS (
    SELECT c.city, sum(f.naira) AS naira
    FROM fact_trades AS f
    JOIN dim_client AS c ON c.client_key = f.client_key
    GROUP BY c.city
),
as_it_is AS (
    SELECT newest.city, sum(f.naira) AS naira
    FROM fact_trades AS f
    JOIN dim_client AS c ON c.client_key = f.client_key
    JOIN dim_client AS newest ON newest.client_no = c.client_no AND newest.is_newest
    GROUP BY newest.city
)
SELECT coalesce(w.city, i.city) AS city, w.naira AS as_it_was, i.naira AS as_it_is
FROM as_it_was AS w
FULL JOIN as_it_is AS i ON i.city = w.city
ORDER BY city;
