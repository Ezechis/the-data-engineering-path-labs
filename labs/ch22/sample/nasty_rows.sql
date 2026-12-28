-- Three trades. Each of them is here because of one mistake.
INSERT INTO clients VALUES ('0000001', 'Kola Bello', 'Ibadan', 3);
INSERT INTO securities VALUES ('ALPHACEM', 'Alpha Cement Plc', NULL);
INSERT INTO trades VALUES
    ('T-1', '2025-03-12', '0000001', 'ALPHACEM', 'BUY', 10, 100.00),  -- March, and a year too early
    ('T-2', '2026-03-31', '0000001', 'ALPHACEM', 'BUY', 10, 100.00),  -- the last day of the month
    ('T-3', '2026-03-12', '0000001', 'ALPHACEM', 'BUY', 10, 100.40);  -- a price with kobo in it
