{{ config(materialized='incremental', incremental_strategy='append',
          pre_hook="{% if is_incremental() %} DELETE FROM {{ this }} WHERE day IN {{ days_touched() }} {% endif %}") }}

SELECT f.trade_id, f.day, d.month, d.month_name, d.weekday,
       b.branch,
       c.client_no, c.client, c.city, c.risk_profile,
       s.symbol, s.company, s.sector,
       f.side, f.quantity, f.naira, f.commission_ngn
FROM {{ ref('fact_trades') }} AS f
JOIN {{ ref('dim_day') }} AS d ON d.day = f.day
JOIN {{ ref('dim_branch') }} AS b ON b.branch_key = f.branch_key
JOIN {{ ref('dim_client') }} AS c ON c.client_key = f.client_key
JOIN {{ ref('dim_security') }} AS s ON s.security_key = f.security_key
{% if is_incremental() %}
WHERE f.day IN {{ days_touched() }}
{% endif %}
