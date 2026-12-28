-- table: dim_security
-- one row is: security_key
-- never blank: symbol, company, sector
SELECT row_number() OVER (ORDER BY symbol) AS security_key,
       symbol, company, coalesce(sector, 'Not known') AS sector
FROM securities
