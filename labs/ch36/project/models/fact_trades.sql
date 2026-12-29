{{ config(materialized='incremental', incremental_strategy='append',
          pre_hook="{% if is_incremental() %} DELETE FROM {{ this }} WHERE day IN {{ days_touched() }} {% endif %}") }}

WITH last_note AS (
    SELECT trade_id, max_by(commission_ngn, note_no) AS commission_ngn
    FROM {{ source('brokerage', 'contract_notes') }}
    GROUP BY trade_id
)
SELECT t.trade_id,
       t.trade_date AS day, c.client_key, s.security_key, b.branch_key,
       t.side, t.quantity,
       t.quantity * t.price_ngn AS naira,
       n.commission_ngn
FROM {{ source('brokerage', 'trades') }} AS t
LEFT JOIN {{ source('brokerage', 'trade_branch') }} AS h ON h.trade_id = t.trade_id
LEFT JOIN last_note AS n ON n.trade_id = t.trade_id
LEFT JOIN {{ ref('dim_client') }} AS c ON c.client_no = t.client_no
                       AND t.trade_date >= c.valid_from AND t.trade_date < c.valid_until
LEFT JOIN {{ ref('dim_security') }} AS s ON s.symbol = t.symbol
LEFT JOIN {{ ref('dim_branch') }} AS b ON b.branch_code = coalesce(h.branch_code, 'APP')
{% if is_incremental() %}
WHERE t.trade_date IN {{ days_touched() }}
{% endif %}
