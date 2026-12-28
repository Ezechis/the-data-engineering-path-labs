-- One way to answer the questions of Lab 18, Part B.

-- Question 1: Adaeze Obi's risk profile is 3 from today
BEGIN;
UPDATE clients SET risk_profile = 3 WHERE client_no = '0004127';
SELECT client_no, name, risk_profile FROM clients WHERE client_no = '0004127';
COMMIT;

-- Question 2: 100,000 naira from Adaeze Obi's account to the Kola Bello with the number 0013350
BEGIN;
UPDATE cash SET balance_ngn = balance_ngn - 100000 WHERE client_no = '0004127';
UPDATE cash SET balance_ngn = balance_ngn + 100000 WHERE client_no = '0013350';
SELECT client_no, balance_ngn, sum(balance_ngn) OVER () AS together FROM cash ORDER BY client_no;
COMMIT;

-- Question 3: two clients from a branch. One is new, and one has moved
INSERT INTO clients (client_no, name, city, risk_profile) VALUES
    ('0046190', 'Ibrahim Sani', 'Zaria', 1),
    ('0093321', 'Musa Danjuma', 'Zaria', 2)
ON CONFLICT (client_no) DO UPDATE SET city = excluded.city;
SELECT client_no, name, city FROM clients WHERE city = 'Zaria' ORDER BY client_no;
