-- Step 1: who belongs to this trade?
SELECT * FROM link_trade WHERE trade_id = 'T-1062';

-- Step 2: what the vault has been told about one client
SELECT * FROM sat_client WHERE client_no = '0004127' ORDER BY true_from;

-- Step 3: how many clients have we, both firms together?
WITH both_firms AS (
    SELECT client_no, name FROM clients
    UNION ALL
    SELECT client_no, name FROM smaller_firm_clients
)
SELECT count(*) AS numbers, count(DISTINCT name) AS names
FROM both_firms;

-- Step 4: which names come more than once?
WITH both_firms AS (
    SELECT client_no, name, city FROM clients
    UNION ALL
    SELECT client_no, name, city FROM smaller_firm_clients
)
SELECT name, client_no, city
FROM both_firms
WHERE name IN (SELECT name FROM both_firms GROUP BY name HAVING count(*) > 1)
ORDER BY name, client_no;

-- Step 5: what somebody has decided
SELECT client_no, smaller_no, decided_by AS who, decided_on, because FROM same_person;

-- Step 6: the number of people
SELECT (SELECT count(*) FROM hub_client) AS numbers,
       (SELECT count(*) FROM same_person) AS the_same,
       (SELECT count(*) FROM hub_client) - (SELECT count(*) FROM same_person) AS people;
