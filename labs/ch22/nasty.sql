-- Nasty rows. Each of them is here because it has made somebody's question go wrong.

-- Two clients with one name. The third has no trade, no order and no address.
INSERT INTO clients VALUES
    ('0000001', 'Kola Bello', 'Ibadan', 3),
    ('0000002', 'Kola Bello', 'Abuja', 2),
    ('0000003', 'Halima Yusuf', 'Enugu', 2);

-- Two addresses for one client, and none for the others.
INSERT INTO client_emails VALUES
    ('0000001', 'kola@example.com'),
    ('0000001', 'bello@example.org');

-- A company without a sector.
INSERT INTO securities VALUES
    ('ALPHACEM', 'Alpha Cement Plc', 'Industrial goods'),
    ('CHIBANK', 'Chi Bank Plc', 'Financial services'),
    ('GREENAGRO', 'Green Agro Plc', NULL);

-- Two trades of one client on one day.
INSERT INTO trades VALUES
    ('T-1', '2026-01-19', '0000001', 'ALPHACEM', 'BUY', 10, 100.00),
    ('T-2', '2026-01-20', '0000001', 'CHIBANK', 'BUY', 20, 50.00),
    ('T-3', '2026-01-20', '0000001', 'ALPHACEM', 'SELL', 5, 100.00),
    ('T-4', '2026-01-19', '0000002', 'CHIBANK', 'BUY', 40, 50.00);

-- The second order came on the last afternoon of the month.
INSERT INTO orders VALUES
    ('O-1', '2026-01-05 09:00:00', '0000001', 'ALPHACEM', 'BUY', 10, NULL, 'APP', NULL),
    ('O-2', '2026-01-31 15:30:00', '0000002', 'CHIBANK', 'BUY', 40, NULL, NULL, NULL);

-- A second currency on the 19th, and no rate at all on the 20th.
INSERT INTO fx_rate VALUES
    ('2026-01-19', 'US DOLLAR', 1449, 1450, 1451),
    ('2026-01-19', 'POUNDS STERLING', 1957, 1958, 1959);
