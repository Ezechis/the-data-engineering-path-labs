-- table: dim_client
-- one row is: client_key
-- never blank: client_no, client, city, risk_profile
SELECT row_number() OVER (ORDER BY client_no) AS client_key,
       client_no, name AS client, city, risk_profile
FROM clients
