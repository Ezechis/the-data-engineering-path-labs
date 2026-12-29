-- Is every naira of the trades on the sales page? A check asks for what is wrong, so no rows is good news.
SELECT trades.naira AS in_the_trades, page.naira AS on_the_page
FROM (SELECT sum(quantity * price_ngn) AS naira FROM {{ ref('newest_trades') }}) AS trades,
     (SELECT sum(naira) AS naira FROM {{ ref('sales_page') }}) AS page
WHERE trades.naira <> page.naira
