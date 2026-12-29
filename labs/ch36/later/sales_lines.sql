{{ config(materialized='incremental', incremental_strategy='delete+insert', unique_key='day') }}

-- One row for each trade, with its naira, and with words in place of codes.
SELECT t.trade_id,
       t.trade_date AS day,
       coalesce(b.branch, 'The app') AS branch,
       coalesce(s.sector, 'Not known') AS sector,
       t.quantity * t.price_ngn AS naira,
       t.answered_on
FROM {{ ref('newest_trades') }} AS t
LEFT JOIN {{ source('store', 'branches') }} AS b ON b.branch_code = t.branch_code
LEFT JOIN {{ source('store', 'securities') }} AS s ON s.symbol = t.symbol
{% if is_incremental() %}
WHERE t.trade_date IN (
    SELECT trade_date FROM {{ ref('newest_trades') }}
    WHERE answered_on > (SELECT max(answered_on) FROM {{ this }})
)
{% endif %}
