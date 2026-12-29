-- One row for each trade, and beside it how many trades of that day came by the app.
SELECT t.trade_id,
       t.trade_date AS day,
       coalesce(b.branch, 'The app') AS branch,
       coalesce(s.sector, 'Not known') AS sector,
       t.quantity * t.price_ngn AS naira,
       a.by_app AS by_app_that_day,
       t.answered_on
FROM {{ ref('newest_trades') }} AS t
LEFT JOIN {{ source('store', 'branches') }} AS b ON b.branch_code = t.branch_code
LEFT JOIN {{ source('store', 'securities') }} AS s ON s.symbol = t.symbol
LEFT JOIN {{ ref('app_page') }} AS a ON a.day = t.trade_date
