SELECT row_number() OVER (ORDER BY client_no, valid_from) AS client_key,
       client_no, name AS client, city, risk_profile, valid_from, valid_until,
       valid_until = DATE '9999-12-31' AS is_newest
FROM {{ source('brokerage', 'client_history') }}
