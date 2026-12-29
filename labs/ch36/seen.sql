-- Step 1: What the snapshot remembers of Halima Yusuf.
SELECT risk_profile, dbt_valid_from::DATE AS from_day, dbt_valid_to::DATE AS until_day
FROM clients_seen
WHERE client_no = '0031544'
ORDER BY dbt_valid_from;

-- Step 2: What the slips say about her.
SELECT risk_profile, holds_from, entered_at
FROM read_csv('data/slips.csv', types = {'client_no': 'VARCHAR'})
WHERE client_no = '0031544'
ORDER BY holds_from;

-- Step 3: Which profile did she have on Thursday, 14 January?
SELECT 'the snapshot' AS who, any_value(risk_profile)::VARCHAR AS risk_profile
FROM clients_seen
WHERE client_no = '0031544' AND DATE '2027-01-14' >= dbt_valid_from AND DATE '2027-01-14' < coalesce(dbt_valid_to, DATE '9999-12-31')
UNION ALL
SELECT 'the slips', max_by(risk_profile, holds_from)::VARCHAR
FROM read_csv('data/slips.csv', types = {'client_no': 'VARCHAR'})
WHERE client_no = '0031544' AND holds_from <= DATE '2027-01-14';
