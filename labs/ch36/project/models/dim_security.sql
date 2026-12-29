SELECT row_number() OVER (ORDER BY symbol) AS security_key,
       symbol, company, coalesce(sector, 'Not known') AS sector
FROM {{ source('brokerage', 'securities') }}
